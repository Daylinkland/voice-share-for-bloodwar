"""NVDA controls for sharing audio to a game or voice-chat application."""
import json
import os
from pathlib import Path
from queue import Queue
import subprocess
from threading import Thread

import config
import globalPluginHandler
import globalVars
import gui
from gui import guiHelper, settingsDialogs
from logHandler import log
from scriptHandler import script
import ui
import wx

SECTION = "imScreenShare"
CATEGORY = "I'M Screen Share"
MODES = (("voice", "Microphone only"), ("desktop", "Desktop audio only"), ("both", "Microphone and desktop audio"))
EXE = Path(__file__).parent / "ScreenShareEngine.exe"
DRIVER_RECOVERY = Path(os.environ["LOCALAPPDATA"]) / "IM Screen Share" / "driver-setup.json"
PLUGIN = None


class Worker:
    def __init__(self, listener):
        self.listener = listener
        self.process = None
        self.closed = False
        self.requests = Queue()
        Thread(target=self.write, name="Screen share commands", daemon=True).start()

    def send(self, request):
        self.requests.put(request)

    def close(self):
        self.closed = True
        self.requests.put(None)

    def write(self):
        while True:
            request = self.requests.get()
            if request is None:
                if self.process and self.process.stdin:
                    self.process.stdin.close()  # EOF requests clean audio rollback.
                return
            try:
                if not self.process or self.process.poll() is not None:
                    self.process = subprocess.Popen(
                        [str(EXE)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                    Thread(target=self.read, args=(self.process,), name="Screen share feedback", daemon=True).start()
                self.process.stdin.write(json.dumps(request) + "\n")
                self.process.stdin.flush()
            except OSError as error:
                log.warning("Screen Share worker failed to start or write", exc_info=True)
                wx.CallAfter(self.listener, {"id": request["id"], "ok": False, "active": False,
                                             "error": f"Audio helper unavailable. {error}"})

    def read(self, process):
        try:
            for line in process.stdout:
                try:
                    message = json.loads(line)
                except ValueError:
                    log.debugWarning("Screen Share ignored non-protocol output")
                    continue
                wx.CallAfter(self.listener, message)
        finally:
            process.stdout.close()
            if not self.closed:
                wx.CallAfter(self.listener, {"disconnect": True, "active": False})


class ScreenShareSettings(settingsDialogs.SettingsPanel):
    title = CATEGORY

    def makeSettings(self, settingsSizer):
        settings = config.conf[SECTION]
        helper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
        self.mode = helper.addLabeledControl("Sharing &mode", wx.Choice, choices=[label for _, label in MODES])
        self.mode.SetSelection(next((i for i, (key, _) in enumerate(MODES) if key == settings["mode"]), 0))
        self.mic = helper.addLabeledControl("&Microphone", wx.Choice)
        self.output = helper.addLabeledControl("Local &playback while sharing", wx.Choice)
        self.app = helper.addLabeledControl("&Game or voice-chat app", wx.Choice)
        self.extra = helper.addLabeledControl("&Extra game executable names, separated by commas", wx.TextCtrl,
                                              value=settings["extra"])
        self.micLevel = helper.addLabeledControl("Microphone &volume for friends", wx.SpinCtrl,
                                                 min=0, max=400, initial=settings["micLevel"])
        self.desktopLevel = helper.addLabeledControl("&Desktop volume for friends", wx.SpinCtrl,
                                                     min=0, max=600, initial=settings["desktopLevel"])
        self.refresh = helper.addItem(wx.Button(self, label="&Refresh devices and running apps"))
        self.refresh.Bind(wx.EVT_BUTTON, self.onRefresh)
        driver = helper.addItem(wx.Button(self, label="&Set up included VB-Audio driver"))
        driver.Bind(wx.EVT_BUTTON, lambda _: PLUGIN.confirm_driver(self) if PLUGIN else None)
        self.options = {}
        self.populate({}, {key: settings[key] for key in ("mic", "output", "app")})
        self.onRefresh()

    def populate(self, result, selection):
        for key, choice, entries, default in (
            ("mic", self.mic, result.get("mics", []), {"id": "", "label": "Windows default microphone"}),
            ("output", self.output, result.get("outputs", []), {"id": "", "label": "Follow Windows playback"}),
            ("app", self.app, result.get("apps", []), {"id": "bloodwar", "label": "Bloodwar"}),
        ):
            rows = entries.copy()
            if not any(row["id"] == default["id"] for row in rows):
                rows.insert(0, default)
            if not any(row["id"] == selection[key] for row in rows):
                rows.append({"id": selection[key], "label": f"Saved selection: {selection[key]}"})
            self.options[key] = rows
            choice.SetItems([row["label"] for row in rows])
            choice.SetSelection(next(i for i, row in enumerate(rows) if row["id"] == selection[key]))

    def selections(self):
        return {key: self.options[key][max(0, control.GetSelection())]["id"]
                for key, control in (("mic", self.mic), ("output", self.output), ("app", self.app))}

    def onRefresh(self, event=None):
        self.refresh.Disable()
        def loaded(result):
            if not self:
                return
            self.refresh.Enable()
            if result["ok"]:
                self.populate(result, self.selections())
                if event is not None:
                    ui.message("Screen Share devices and apps refreshed.")
            elif event is not None:
                ui.message(result["error"])
        if PLUGIN:
            PLUGIN.request("discover", loaded, extra=self.extra.GetValue())

    def onSave(self):
        settings = config.conf[SECTION]
        for key, value in self.selections().items():
            settings[key] = value
        settings["mode"] = MODES[self.mode.GetSelection()][0]
        settings["extra"] = self.extra.GetValue()
        settings["micLevel"] = self.micLevel.GetValue()
        settings["desktopLevel"] = self.desktopLevel.GetValue()
        if PLUGIN and PLUGIN.active:
            PLUGIN.sync("Screen Share settings updated.")


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        global PLUGIN
        self.worker = None
        if globalVars.appArgs.secure:
            return
        config.conf.spec[SECTION] = {
            "app": "string(default=bloodwar)", "extra": "string(default='')",
            "mode": "option(voice, desktop, both, default=voice)",
            "mic": "string(default='')", "output": "string(default='')",
            "micLevel": "integer(default=100, min=0, max=400)",
            "desktopLevel": "integer(default=100, min=0, max=600)",
        }
        self.active = False
        self.transition = False
        self.callbacks = {}
        self.next_id = 0
        self.worker = Worker(self.receive)
        PLUGIN = self
        settingsDialogs.NVDASettingsDialog.categoryClasses.append(ScreenShareSettings)
        log.info("IM Screen Share: loaded with sharing off")
        if DRIVER_RECOVERY.is_file():
            wx.CallLater(2000, self.recover_driver)

    def terminate(self):
        global PLUGIN
        if self.worker:
            settingsDialogs.NVDASettingsDialog.categoryClasses.remove(ScreenShareSettings)
            self.worker.close()
            self.worker = None
            self.callbacks.clear()
            PLUGIN = None
        super().terminate()

    def recover_driver(self, attempts=3):
        if not self.worker or self.active or not DRIVER_RECOVERY.is_file():
            return

        def finished(result):
            if not result["ok"]:
                log.warning("Screen Share playback recovery failed: %s", result["error"])
            elif result.get("restored"):
                ui.message("Screen Share restored your usual Windows audio.")
            if result["ok"] and not result.get("restartRequired") and not result.get("recoveryPending"):
                status = result.get("driverStatus")
                if status == "ready":
                    ui.message("The Voicemeeter driver is ready. Press NVDA 9 to share.")
                elif status in ("missing", "incomplete"):
                    ui.message("The Voicemeeter microphone is unavailable. Open the included driver setup again.")
            if result.get("recoveryPending") or not result["ok"]:
                if attempts > 1:
                    wx.CallLater(1500, self.recover_driver, attempts - 1)
                else:
                    ui.message("Screen Share could not restore every audio device. Check your speakers or headphones in Windows Sound settings.")

        self.request("recover-driver-setup", finished)

    def confirm_driver(self, parent=None):
        if self.transition or self.active:
            ui.message("Stop sharing and wait for Screen Share to finish before setting up the driver.")
            return
        self.transition = True
        try:
            choice = gui.messageBox(
                "Open the Voicemeeter Standard setup included in this add-on? "
                "Approve Windows administrator access, then choose Install in the VB-Audio window. "
                "Restart Windows when the setup asks. "
                "The add-on saves your regular playback and microphone devices. "
                "Voicemeeter is donationware from VB-Audio. Contributions are welcome at www.voicemeeter.com.",
                "Set up Screen Share audio", wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION, parent,
            )
        finally:
            self.transition = False
        if choice != wx.YES:
            return
        self.transition = True

        def finished(result):
            self.transition = False
            if not result["ok"]:
                ui.message(f"Driver setup: {result['error']}")
            elif result.get("canceled"):
                ui.message("Driver setup canceled.")
            elif result.get("setupNotInstalled"):
                ui.message("Setup closed without installing the driver. Open setup again and choose Install.")
            elif result.get("driverRemoved"):
                ui.message("Voicemeeter was removed. Restart Windows, then open setup again and choose Install.")
            elif result.get("restartRequired"):
                ui.message("Restart Windows, then press NVDA 9 to check the Voicemeeter microphone.")
            elif result.get("recoveryPending"):
                ui.message("Reconnect your usual Windows audio device before starting Screen Share.")
            else:
                ui.message("The Voicemeeter audio driver is already installed.")

        self.request("install-driver", finished)
        ui.message("Opening VB-Audio setup. Approve Windows administrator access, then choose Install.")

    def receive(self, result):
        if not self.worker:
            return
        was_active = self.active
        self.active = result.get("active", self.active)
        if result.get("disconnect"):
            self.transition = False
            pending, self.callbacks = self.callbacks, {}
            error = {"ok": False, "error": "Screen Share audio helper closed."}
            for callback in pending.values():
                callback(error)
            if was_active and not pending:
                ui.message("Screen sharing stopped. The audio helper closed.")
        elif "event" in result:
            ui.message(result["event"])
        else:
            callback = self.callbacks.pop(result.get("id"), None)
            if callback:
                callback(result)

    @property
    def settings(self):
        return config.conf[SECTION]

    def snapshot(self):
        return {key: self.settings[key] for key in ("app", "extra", "mode", "mic", "output", "micLevel", "desktopLevel")}

    def request(self, command, callback, **payload):
        self.next_id += 1
        self.callbacks[self.next_id] = callback
        self.worker.send({"id": self.next_id, "command": command, **payload})

    def sync(self, spoken, *, on_failure=None):
        if not self.active:
            ui.message(spoken)
            return
        def finished(result):
            if result["ok"]:
                if result.get("targetChanged"):
                    ui.message(f"{spoken} Reopen this app's microphone or rejoin its voice chat.")
                else:
                    ui.message(spoken)
            else:
                if on_failure:
                    on_failure()
                prefix = "Change could not be applied." if result.get("active") else "Sharing stopped."
                ui.message(f"{prefix} {result['error']}")
        self.request("update", finished, settings=self.snapshot())

    def adjust(self, key, delta, label):
        if not self.worker:
            return
        limit = 600 if key == "desktopLevel" else 400
        previous = self.settings[key]
        level = max(0, min(limit, previous + delta))
        self.settings[key] = level
        def restore():
            if self.settings[key] == level:
                self.settings[key] = previous
        note = ""
        if key == "micLevel" and self.active and self.settings["mode"] == "desktop":
            note = " The microphone is off in desktop-only mode."
        self.sync(f"{label} {level} percent.{note}", on_failure=restore)

    def cycle(self, key, list_key, default, prefix):
        if not self.worker:
            return
        def discovered(result):
            if not result["ok"]:
                ui.message(result["error"])
                return
            items = result[list_key]
            if default:
                items = [default] + items
            if not items:
                ui.message("No supported game or voice-chat app is running. Open Bloodwar or add an executable in settings.")
                return
            current = next((i for i, item in enumerate(items) if item["id"] == self.settings[key]), -1)
            choice = items[(current + 1) % len(items)]
            self.settings[key] = choice["id"]
            self.sync(f"{prefix}{choice['label']}.")
        self.request("discover", discovered, extra=self.settings["extra"])

    @script(description="Turn outgoing audio sharing on or off", category=CATEGORY, gesture="kb:NVDA+9")
    def script_toggle(self, gesture):
        if not self.worker:
            return
        if self.transition:
            ui.message("Screen Share is applying the previous command.")
            return
        self.transition = True
        starting = not self.active
        selected = self.snapshot()
        def completed(result):
            self.transition = False
            if not result["ok"]:
                ui.message(f"Screen Share: {result['error']}")
            elif result.get("needsDriver"):
                self.confirm_driver()
            elif result.get("restartRequired"):
                ui.message("Restart Windows to finish installing the included VB-Audio driver.")
            elif result.get("recoveryPending"):
                ui.message("Reconnect your usual Windows audio device before sharing.")
            elif starting:
                label = dict(MODES)[selected["mode"]]
                detail = " Press Alt V twice in Bloodwar to refresh its microphone." if result["app"] == "Bloodwar" else " Rejoin voice chat if needed."
                ui.message(f"Sharing {label.lower()} to {result['app']}.{detail}")
                if self.snapshot() != selected:
                    self.sync("Sharing settings updated.")
            else:
                ui.message("Sharing off.")
        if starting:
            self.request("start", completed, settings=selected)
        else:
            self.request("stop", completed)

    @script(description="Cycle microphone, desktop audio, and both", category=CATEGORY, gesture="kb:NVDA+shift+9")
    def script_mode(self, gesture):
        if not self.worker:
            return
        index = next(i for i, (key, _) in enumerate(MODES) if key == self.settings["mode"])
        key, label = MODES[(index + 1) % len(MODES)]
        self.settings["mode"] = key
        self.sync(f"{label}. {'Incoming chat and screen reader speech are included.' if key != 'voice' else ''}".rstrip())

    @script(description="Raise the desktop volume friends hear", category=CATEGORY, gesture="kb:NVDA+g")
    def script_desktopUp(self, gesture):
        if self.worker:
            step = 25 if self.settings["desktopLevel"] >= 150 else 5
            self.adjust("desktopLevel", step, "Shared desktop volume")

    @script(description="Lower the desktop volume friends hear", category=CATEGORY, gesture="kb:NVDA+shift+g")
    def script_desktopDown(self, gesture):
        if self.worker:
            step = 25 if self.settings["desktopLevel"] > 150 else 5
            self.adjust("desktopLevel", -step, "Shared desktop volume")

    @script(description="Raise the microphone volume friends hear", category=CATEGORY, gesture="kb:NVDA+alt+v")
    def script_micUp(self, gesture):
        if self.worker:
            step = 25 if self.settings["micLevel"] >= 150 else 10
            self.adjust("micLevel", step, "Shared microphone volume")

    @script(description="Lower the microphone volume friends hear", category=CATEGORY, gesture="kb:NVDA+alt+shift+v")
    def script_micDown(self, gesture):
        if self.worker:
            step = 25 if self.settings["micLevel"] > 150 else 10
            self.adjust("micLevel", -step, "Shared microphone volume")

    @script(description="Cycle available microphones", category=CATEGORY, gesture="kb:NVDA+0")
    def script_microphone(self, gesture):
        self.cycle("mic", "mics", {"id": "", "label": "Windows default microphone"}, "Microphone: ")

    @script(description="Cycle running games and voice-chat apps", category=CATEGORY, gesture="kb:NVDA+shift+0")
    def script_target(self, gesture):
        self.cycle("app", "apps", None, "")

    @script(description="Cycle local playback devices while sharing", category=CATEGORY, gesture="kb:NVDA+minus")
    def script_output(self, gesture):
        self.cycle("output", "outputs", {"id": "", "label": "Follow Windows playback"}, "Local playback while sharing: ")

    @script(description="Report Screen Share status", category=CATEGORY, gesture="kb:NVDA+equals")
    def script_status(self, gesture):
        if self.worker:
            state = "on" if self.active else "off"
            mode = dict(MODES)[self.settings["mode"]]
            ui.message(f"Sharing {state}. {mode}. Microphone {self.settings['micLevel']} percent. Desktop {self.settings['desktopLevel']} percent.")

