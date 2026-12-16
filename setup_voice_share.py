"""Per-user installation, recovery, and console entry point."""
import argparse
import ctypes as c
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import voice_share as audio

TITLE = "Voice Share for Bloodwar"
APP_DIR = Path(os.environ["LOCALAPPDATA"]) / TITLE
APP_EXE = APP_DIR / f"{TITLE}.exe"
AUDIO_BACKUP = APP_DIR / "before-driver-install.json"
DEVICE_LABEL = "{a45c254e-df1c-4efd-8020-67d146a850e0},2"
DRIVER_LABEL = "{b3f8fa53-0004-438e-9003-51a46e139bfc},6"


def device_label(device, flow):
    label = audio.property_value(device, flow, DEVICE_LABEL)
    driver = audio.property_value(device, flow, DRIVER_LABEL)
    return " - ".join(filter(None, (label, driver))) or "Unnamed audio device"


def original_defaults():
    try:
        saved = json.loads(AUDIO_BACKUP.read_text(encoding="utf-8"))
        return {(flow, role): endpoint for flow, role, endpoint in saved}
    except (OSError, ValueError, TypeError):
        return {}


def affected_defaults(devices, flow):
    roles = []
    for role in range(3):
        device = audio.default_device(devices, flow, role)
        try:
            if not device or audio.is_voicemeeter(device, flow):
                roles.append(role)
        finally:
            if device:
                audio.com(device, 2, [])
    return roles


def choose_device(label, candidates):
    if not candidates:
        print(f"No regular {label} device is connected. Reconnect it and run this tool again.")
        return None
    print(f"Choose your regular {label} device.")
    choices = list(candidates.items())
    for index, (_, name) in enumerate(choices, 1):
        print(f"{index}. {name}")
    while True:
        answer = input("Enter a number, or press Enter to skip: ").strip()
        if not answer:
            return None
        try:
            index = int(answer)
        except ValueError:
            index = 0
        if 1 <= index <= len(choices):
            return choices[index - 1][0]
        print("Choose a device number from the list.")


def restore_audio():
    print("Restore Windows Audio")
    print("Close Voice Share before restoring your audio. This can run without Bloodwar.")
    saved = original_defaults()
    devices = audio.enumerator()
    policy = audio.P()
    changes = 0
    needs_repair = False
    try:
        for flow, label in enumerate(("playback", "microphone")):
            roles = affected_defaults(devices, flow)
            if not roles:
                continue
            needs_repair = True
            candidates = {
                audio.device_id(device): device_label(device, flow)
                for device in audio.active_devices(devices, flow)
                if not audio.is_voicemeeter(device, flow)
            }
            manual = None
            if any(saved.get((flow, role)) not in candidates for role in roles):
                manual = choose_device(label, candidates)
            for role in roles:
                endpoint = saved.get((flow, role))
                if endpoint not in candidates:
                    endpoint = manual
                if not endpoint:
                    continue
                if not policy:
                    policy = audio.instance(
                        "870AF99C-171D-4F9E-AF0D-E63DF40C2BC9",
                        "F8679F50-850A-41CF-9C72-430F290290C8",
                    )
                audio.call(policy, 13, [audio.w.LPCWSTR, audio.I], endpoint, role)
                actual = audio.default_device(devices, flow, role)
                try:
                    if not actual or audio.device_id(actual) != endpoint:
                        raise OSError(f"Windows did not confirm the {label} change.")
                finally:
                    if actual:
                        audio.com(actual, 2, [])
                changes += 1
            if not affected_defaults(devices, flow):
                print(f"Windows {label} is back on your regular device.")
        if not needs_repair:
            print("Windows is already using regular playback and microphone devices.")
        elif not changes:
            print("No audio settings were changed.")
    finally:
        if policy:
            audio.com(policy, 2, [])
        audio.com(devices, 2, [])


def install():
    if not getattr(sys, "frozen", False):
        raise OSError("Run Voice Share for Bloodwar Setup.exe to install.")
    APP_DIR.mkdir(parents=True, exist_ok=True)
    if Path(sys.executable).resolve() != APP_EXE.resolve():
        staged = APP_EXE.with_suffix(".exe.new")
        shutil.copyfile(sys.executable, staged)
        staged.replace(APP_EXE)
    env = dict(os.environ, VOICE_SHARE_APP_PATH=str(APP_EXE))
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
foreach ($folder in @([Environment]::GetFolderPath('DesktopDirectory'), [Environment]::GetFolderPath('Programs'))) {
    foreach ($name in @('Voice Share for Bloodwar', 'Restore Windows Audio')) {
        $shortcut = $shell.CreateShortcut((Join-Path $folder "$name.lnk"))
        $shortcut.TargetPath = $env:VOICE_SHARE_APP_PATH
        $shortcut.WorkingDirectory = Split-Path -Parent $env:VOICE_SHARE_APP_PATH
        if ($name -eq 'Restore Windows Audio') { $shortcut.Arguments = '--restore-audio' }
        $shortcut.Save()
    }
}
"""], env=env, creationflags=subprocess.CREATE_NO_WINDOW, timeout=30, check=True,
    )
    print("Installed. Desktop and Start menu shortcuts are ready.")
    if not (audio.INSTALL / "voicemeeter_x64.exe").is_file():
        print("Sharing requires Voicemeeter Standard from https://vb-audio.com/Voicemeeter/.")
        print("Verify regular Windows playback after installing that driver before you start sharing.")


def verify():
    sd, _ = audio.wasapi()
    print(f"Windows WASAPI is available. {sd.get_portaudio_version()[1]}")
    print("Playback:", audio.normal_audio_name(0))
    print("Microphone:", audio.normal_audio_name(1))
    print("Virtual microphone:", audio.virtual_microphone_path())


def run():
    parser = argparse.ArgumentParser(description=TITLE)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--install", action="store_true", help="install Voice Share for the current user")
    actions.add_argument("--check", action="store_true", help="check audio devices without sharing")
    actions.add_argument("--restore-audio", action="store_true", help="restore normal Windows audio")
    args = parser.parse_args()
    is_setup = args.install or Path(sys.executable).stem.casefold().endswith(" setup")
    audio.check(audio.OLE.CoInitialize(None), "Initialize Windows audio")
    had_error = False
    try:
        if args.check:
            verify()
        elif args.restore_audio:
            restore_audio()
        elif is_setup:
            install()
        else:
            if not (audio.INSTALL / "voicemeeter_x64.exe").is_file():
                raise OSError("Voice Share requires Voicemeeter Standard from https://vb-audio.com/Voicemeeter/.")
            audio.normal_audio_name(0)
            audio.main()
    except (OSError, ValueError, subprocess.SubprocessError, EOFError) as error:
        had_error = True
        print(f"Voice Share: {error}", flush=True)
        if args.check:
            raise SystemExit(1)
    finally:
        audio.OLE.CoUninitialize()
    if not args.check and (is_setup or args.restore_audio or had_error) and sys.stdin.isatty():
        try:
            input("Press Enter to close.")
        except EOFError:
            pass


if __name__ == "__main__":
    run()

