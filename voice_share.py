"""Voice and playback sharing for Bloodwar on Windows 11."""
import argparse
from array import array
import winreg
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import struct
import subprocess
from threading import Event, Thread
from time import monotonic, sleep
from uuid import UUID

INSTALL = Path(os.environ["ProgramFiles(x86)"]) / "VB" / "Voicemeeter"
P = c.c_void_p
U = c.c_uint
I = c.c_int
F = c.c_float
Q = c.c_int64
OLE = c.windll.ole32


def guid(value):
    return (c.c_byte * 16).from_buffer_copy(UUID(value).bytes_le)


def check(result, operation):
    if result < 0:
        raise OSError(f"{operation} failed (0x{result & 0xffffffff:08X}).")


def com(obj, slot, types, *values):
    table = c.cast(obj, c.POINTER(c.POINTER(P))).contents
    return c.WINFUNCTYPE(c.c_long, P, *types)(table[slot])(obj, *values)


def call(obj, slot, types, *values):
    check(com(obj, slot, types, *values), "Windows audio")


def instance(class_id, interface_id):
    obj = P()
    check(OLE.CoCreateInstance(c.byref(guid(class_id)), None, 23,
                               c.byref(guid(interface_id)), c.byref(obj)), "Windows audio")
    return obj


def enumerator():
    return instance("BCDE0395-E52F-467C-8E3D-C4579291692E", "A95664D2-9614-4F35-A746-DE8DB63617E6")


def device_id(device):
    value = P()
    call(device, 5, [c.POINTER(P)], c.byref(value))
    try:
        return c.wstring_at(value)
    finally:
        OLE.CoTaskMemFree(value)


def default_device(devices, flow=0, role=1):
    device = P()
    result = com(devices, 4, [I, I, c.POINTER(P)], flow, role, c.byref(device))
    if result & 0xffffffff == 0x80070490:
        return P()
    check(result, "Find Windows default audio device")
    return device


def find_device(devices, endpoint):
    device = P()
    call(devices, 5, [w.LPCWSTR, c.POINTER(P)], endpoint, c.byref(device))
    return device


def property_value(device, flow, property_key):
    kind = ("Render", "Capture")[flow]
    endpoint_key = device_id(device).rsplit(".", 1)[-1]
    base = r"SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio"
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, "\\".join((base, kind, endpoint_key, "Properties"))) as key:
        try:
            return winreg.QueryValueEx(key, property_key)[0]
        except FileNotFoundError:
            return ""


def is_voicemeeter(device, flow):
    name = property_value(device, flow, "{a45c254e-df1c-4efd-8020-67d146a850e0},2")
    driver = property_value(device, flow, "{b3f8fa53-0004-438e-9003-51a46e139bfc},6")
    return "voicemeeter" in f"{name} {driver}".casefold()


def active_devices(devices, flow):
    collection = P()
    call(devices, 3, [I, U, c.POINTER(P)], flow, 1, c.byref(collection))
    try:
        count = U()
        call(collection, 3, [c.POINTER(U)], c.byref(count))
        for index in range(count.value):
            device = P()
            call(collection, 4, [U, c.POINTER(P)], index, c.byref(device))
            try:
                yield device
            finally:
                com(device, 2, [])
    finally:
        com(collection, 2, [])


def virtual_microphone_path():
    devices = enumerator()
    try:
        for device in active_devices(devices, 1):
            endpoint_label = property_value(device, 1, "{a45c254e-df1c-4efd-8020-67d146a850e0},2")
            if endpoint_label.casefold() in ("voicemeeter out b1", "voicemeeter output"):
                return "\\\\?\\SWD#MMDEVAPI#" + device_id(device) + "#{2eef81be-33fa-4800-9670-1cd474972c3f}"
    finally:
        com(devices, 2, [])
    raise OSError("Voicemeeter's virtual microphone is unavailable. If you just installed it, restart Windows.")


def wasapi():
    import sounddevice as sd

    host = next((item for item in sd.query_hostapis() if item["name"] == "Windows WASAPI"), None)
    if not host:
        raise OSError("Windows WASAPI is unavailable.")
    return sd, host


def normal_audio_name(flow):
    sd, host = wasapi()
    index = host["default_input_device" if flow else "default_output_device"]
    if index < 0:
        raise OSError("Windows does not have a default " + ("microphone." if flow else "playback device."))
    name = sd.query_devices(index)["name"]
    if "voicemeeter" in name.casefold():
        raise OSError("Select your regular microphone and playback device in Windows Sound settings first.")
    return name


RUNTIME = c.windll.combase
RUNTIME.WindowsGetStringRawBuffer.restype = w.LPCWSTR


def bloodwar_pid():
    command = (
        "Get-Process -Name bloodwar -ErrorAction SilentlyContinue | "
        "Select-Object -ExpandProperty Id"
    )
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
        capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=8,
    )
    pids = result.stdout.split()
    if len(pids) != 1 or not pids[0].isdigit():
        raise OSError("Open Bloodwar first, then start Voice Share for Bloodwar.")
    return int(pids[0])


def make_hstring(value):
    handle = P()
    if value:
        check(RUNTIME.WindowsCreateString(w.LPCWSTR(value), len(value), c.byref(handle)), "Prepare Windows audio setting")
    return handle


class BloodwarInput:
    """Change only Bloodwar's recording-device preference in Windows Volume mixer."""
    def __init__(self, pid):
        self.pid = pid
        self.virtual_path = virtual_microphone_path()
        class_name = make_hstring("Windows.Media.Internal.AudioPolicyConfig")
        self.factory = P()
        iid = guid("ab3d4648-e242-459f-b02f-541c70306324")
        try:
            check(RUNTIME.RoGetActivationFactory(class_name, c.byref(iid), c.byref(self.factory)),
                  "Open Windows app audio settings")
        finally:
            RUNTIME.WindowsDeleteString(class_name)
        self.saved = None

    def get(self, role):
        value = P()
        result = com(self.factory, 26, [U, I, I, c.POINTER(P)], self.pid, 1, role, c.byref(value))
        try:
            if result & 0xffffffff == 0x80070490:
                return None
            check(result, "Read Bloodwar's microphone setting")
            return RUNTIME.WindowsGetStringRawBuffer(value, None) or None
        finally:
            RUNTIME.WindowsDeleteString(value)

    def set(self, role, value):
        handle = make_hstring(value)
        try:
            result = com(self.factory, 25, [U, I, I, P], self.pid, 1, role, handle)
            check(result, "Set Bloodwar's microphone")
        finally:
            RUNTIME.WindowsDeleteString(handle)

    def enable(self):
        if self.saved is not None:
            return False
        previous = [self.get(role) for role in range(3)]
        self.saved = [None if value == self.virtual_path else value for value in previous]
        try:
            for role in range(3):
                self.set(role, self.virtual_path)
            if any(self.get(role) != self.virtual_path for role in range(3)):
                raise OSError("Windows did not confirm the Bloodwar microphone setting.")
        except OSError:
            self.restore()
            raise
        return True

    def restore(self):
        if self.saved is not None:
            for role, value in enumerate(self.saved):
                if self.get(role) == self.virtual_path:
                    self.set(role, value)
            self.saved = None

    def close(self):
        try:
            self.restore()
        finally:
            com(self.factory, 2, [])



class Mixer:
    def __init__(self, start=False):
        self.dll = c.WinDLL(str(INSTALL / "VoicemeeterRemote64.dll"))
        result = self.dll.VBVMR_Login()
        check(result, "Connect to Voicemeeter")
        self.running = result == 0
        self.started_here = False
        try:
            if not self.running and start:
                startup = subprocess.STARTUPINFO()
                startup.dwFlags = subprocess.STARTF_USESHOWWINDOW
                startup.wShowWindow = 0
                self.process = subprocess.Popen([str(INSTALL / "voicemeeter_x64.exe")],
                                 cwd=INSTALL, startupinfo=startup,
                                 creationflags=subprocess.CREATE_NO_WINDOW)
                deadline = monotonic() + 12
                while self.dll.VBVMR_IsParametersDirty() < 0:
                    if monotonic() >= deadline:
                        raise OSError("Voicemeeter did not start.")
                    sleep(0.1)
                self.running = True
                self.started_here = True
        except BaseException:
            self.close()
            raise

    def close(self):
        self.dll.VBVMR_Logout()

    def get(self, parameter):
        self.dll.VBVMR_IsParametersDirty()
        value = F()
        check(self.dll.VBVMR_GetParameterFloat(parameter.encode(), c.byref(value)), parameter)
        return value.value

    def apply(self, parameters):
        script = "".join(f"{name}={value};\n" for name, value in parameters.items())
        result = self.dll.VBVMR_SetParameters(script.encode("ascii"))
        if result != 0:
            raise OSError(f"Voicemeeter rejected its routing settings ({result}).")

    def set_mme_device(self, flow, parameter):
        name = normal_audio_name(flow)
        # Windows MME names are capped at 31 UTF-16 units.
        label = name.encode("utf-16-le")[:62].decode("utf-16-le", errors="ignore")
        direction = ("Output", "Input")[flow]
        count = getattr(self.dll, f"VBVMR_{direction}_GetDeviceNumber")()
        describe = getattr(self.dll, f"VBVMR_{direction}_GetDeviceDescW")
        matches = []
        for index in range(count):
            kind, candidate, hardware = I(), c.create_unicode_buffer(512), c.create_unicode_buffer(512)
            if describe(index, c.byref(kind), candidate, hardware) == 0 and kind.value == 1:
                if candidate.value.casefold() in (name.casefold(), label.casefold()):
                    matches.append(candidate.value)
        if len(matches) != 1:
            raise OSError(f"Voicemeeter could not uniquely match the Windows audio device {name}.")
        check(self.dll.VBVMR_SetParameterStringW(parameter.encode("ascii"), w.LPCWSTR(matches[0])), parameter)

    def route(self, voice, desktop, app_monitor=False):
        self.stop()
        self.set_mme_device(0, "Bus[0].device.mme")
        if voice:
            self.set_mme_device(1, "Strip[0].device.mme")
        sleep(0.5)
        self.apply({
            "Strip[0].A1": 0, "Strip[0].B1": int(voice), "Strip[0].Mute": 0,
            "Strip[1].A1": 0, "Strip[1].B1": 0,
            "Strip[2].A1": int(app_monitor), "Strip[2].B1": int(desktop), "Strip[2].Mute": 0,
            "Bus[0].Mute": 0, "Bus[1].Mute": 0,
        })
        deadline = monotonic() + 3
        while ((self.get("Strip[0].B1"), self.get("Strip[2].B1")) != (voice, desktop)
               or not self.get("Bus[0].device.sr")
               or (voice and not self.get("Strip[0].device.sr"))):
            if monotonic() >= deadline:
                raise OSError("Voicemeeter did not confirm the selected sharing mode.")
            sleep(0.05)

    def stop(self, shutdown=False):
        if self.running:
            self.apply({"Strip[0].B1": 0, "Strip[1].B1": 0, "Strip[2].B1": 0})
            deadline = monotonic() + 2
            while any(self.get(f"Strip[{index}].B1") for index in range(3)):
                if monotonic() >= deadline:
                    raise OSError("Voicemeeter did not confirm that sharing stopped.")
                sleep(0.05)
            if shutdown and self.started_here:
                self.apply({"Command.Shutdown": 1})
                self.process.wait(timeout=10)


class Loopback:
    """Copy the physical playback stream into Voicemeeter using shared WASAPI."""
    def __init__(self):
        self.ready = Event()
        self.stop = Event()
        self.error = None
        self.thread = Thread(target=self.run, daemon=True)

    def start(self):
        self.thread.start()
        if not self.ready.wait(8) or self.error:
            self.close()
            raise OSError(self.error or "Desktop capture did not start.")

    def close(self):
        self.stop.set()
        self.thread.join(5)

    def run(self):
        initialized = False
        client, capture, device, devices = P(), P(), P(), P()
        audio_started = False
        fmt = P()
        try:
            check(OLE.CoInitialize(None), "Initialize desktop capture")
            initialized = True
            sd, host = wasapi()

            devices = enumerator()
            device = default_device(devices)
            if not device or is_voicemeeter(device, 0):
                raise OSError("Desktop sharing needs your regular playback device as Windows output.")
            interface = guid("1CB9AD4C-DBFA-4c32-B178-C2F568A703B2")
            call(device, 3, [P, U, P, c.POINTER(P)], c.byref(interface), 23, None, c.byref(client))
            call(client, 8, [c.POINTER(P)], c.byref(fmt))
            tag, channels, rate, _, block, bits, _ = struct.unpack(
                "<HHIIHHH", c.string_at(fmt, 18))
            if tag == 0xfffe:
                tag = U.from_address(fmt.value + 24).value
            if (tag, bits) not in ((3, 32), (1, 16), (1, 32)) or block != channels * (bits // 8):
                raise OSError(f"Unsupported Windows playback format ({channels} channels, {bits} bit).")
            call(client, 3, [I, U, Q, Q, P, P], 0, 0x20000, 1_000_000, 0, fmt, None)
            iid = guid("C8ADBD64-E71E-48a0-A4DE-185C395CD317")
            call(client, 14, [P, c.POINTER(P)], c.byref(iid), c.byref(capture))
            outputs = [index for index in host["devices"]
                       if sd.query_devices(index)["name"].casefold().startswith("voicemeeter input (")]
            if len(outputs) != 1:
                raise OSError("Could not find the Voicemeeter desktop input.")
            with sd.RawOutputStream(device=outputs[0], channels=2, samplerate=rate, dtype="float32",
                                    extra_settings=sd.WasapiSettings(auto_convert=True)) as stream:
                call(client, 10, [])
                audio_started = True
                self.ready.set()
                frames = U()
                packet = P()
                flags = U()
                while not self.stop.is_set():
                    call(capture, 5, [c.POINTER(U)], c.byref(frames))
                    if not frames.value:
                        self.stop.wait(0.005)
                        continue
                    call(capture, 3, [c.POINTER(P), c.POINTER(U), c.POINTER(U), P, P],
                         c.byref(packet), c.byref(frames), c.byref(flags), None, None)
                    size = frames.value * block
                    data = bytes(size) if flags.value & 2 else c.string_at(packet, size)
                    call(capture, 4, [U], frames)
                    stream.write(stereo_samples(data, tag, bits, channels))
        except Exception as error:
            self.error = str(error)
            if self.ready.is_set():
                print(f"\nDesktop sharing stopped: {error}", flush=True)
        finally:
            self.ready.set()
            if audio_started:
                com(client, 11, [])
            if fmt:
                OLE.CoTaskMemFree(fmt)
            for resource in (capture, client, device, devices):
                if resource:
                    com(resource, 2, [])
            if initialized:
                OLE.CoUninitialize()


def stereo_samples(data, tag, bits, channels):
    if tag == 3 and channels == 2:
        return data
    samples = array("f" if tag == 3 else ("h" if bits == 16 else "i"))
    samples.frombytes(data)
    scale = 1.0 if tag == 3 else 2 ** (1 - bits)
    stereo = array("f")
    right = int(channels > 1)
    for index in range(0, len(samples), channels):
        stereo.append(samples[index] * scale)
        stereo.append(samples[index + right] * scale)
    return stereo.tobytes()


def main():
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = w.HANDLE
    lock = kernel.CreateMutexW(None, False, "Local\\VoiceShareMixerControls")
    if not lock:
        raise OSError("Could not open the Voice Share session lock.")
    if c.get_last_error() == 183:
        raise OSError("Voice Share is already open. Alt+Tab back to its window.")
    mixer = None
    relay = None
    bloodwar_input = BloodwarInput(bloodwar_pid())
    modes = {
        "1": (True, False, False, "Voice only"),
        "2": (False, True, False, "Desktop audio only"),
        "3": (True, True, False, "Voice and desktop audio"),
        "4": (False, True, True, "Selected app audio only"),
        "5": (True, True, True, "Voice and selected app audio"),
    }
    print("Voice Share for Bloodwar.")
    print("Press Enter to share voice and desktop audio, including screen reader speech and call playback.")
    print("1 Voice only. 2 Desktop only. 3 Voice and desktop.")
    print("4 Selected app only. 5 Voice and selected app. 0 Stop. Q Quit.")
    choice = None
    try:
        while True:
            if not choice:
                choice = input("Choose a mode, then press Enter: ").strip().lower() or "3"
            if choice == "q":
                break
            if choice == "0" or choice in modes:
                try:
                    if mixer:
                        mixer.stop()
                    if relay:
                        relay.close()
                        relay = None
                    if choice == "0":
                        if bloodwar_input:
                            bloodwar_input.restore()
                        if mixer:
                            try:
                                mixer.stop(shutdown=True)
                            finally:
                                mixer.close()
                                mixer = None
                        print("Sharing stopped.")
                    else:
                        voice, desktop, app_monitor, label = modes[choice]
                        if not mixer:
                            candidate = Mixer(start=True)
                            if not candidate.started_here:
                                candidate.close()
                                raise OSError("Voicemeeter is already open. Close it before starting Voice Share.")
                            mixer = candidate
                        if desktop and not app_monitor:
                            relay = Loopback()
                            relay.start()
                        mixer.route(voice, desktop, app_monitor)
                        if bloodwar_input.enable():
                            print("In Bloodwar, press Alt+V, wait a second, then press Alt+V again to refresh the microphone.")
                        print(f"{label} selected.")
                except (OSError, ValueError) as error:
                    if bloodwar_input:
                        bloodwar_input.restore()
                    if relay:
                        relay.close()
                        relay = None
                    if mixer:
                        try:
                            mixer.stop(shutdown=True)
                        finally:
                            mixer.close()
                            mixer = None
                    print(f"Sharing stopped: {error}")
            else:
                print("Choose 1 through 5, 0, or Q.")
            choice = None
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        try:
            if bloodwar_input:
                bloodwar_input.close()
        finally:
            if relay:
                relay.close()
            if mixer:
                try:
                    mixer.stop(shutdown=True)
                finally:
                    mixer.close()


