"""Per-user setup and console entry point for Voice Share for Bloodwar."""
import argparse
import ctypes as c
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

import voice_share as audio

TITLE = "Voice Share for Bloodwar"
APP_DIR = Path(os.environ["LOCALAPPDATA"]) / "Voice Share for Bloodwar"
APP_EXE = APP_DIR / f"{TITLE}.exe"
AUDIO_BACKUP = APP_DIR / "before-driver-install.json"
DRIVER_ZIP = "VoicemeeterSetup_v1134.zip"
DRIVER_FILE = "voicemeetersetup.exe"
DRIVER_SHA256 = "c154a316d21b743c168de9a70c9cf00619243c459b93014069e45f36c238cb87"


def resource(name):
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / name


def powershell(script, env=None):
    return subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        env=env, text=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW,
        timeout=300, check=True,
    )


def default_endpoints():
    devices = audio.enumerator()
    try:
        defaults = []
        for flow in range(2):
            for role in range(3):
                device = audio.default_device(devices, flow, role)
                if device:
                    try:
                        defaults.append([flow, role, audio.device_id(device)])
                    finally:
                        audio.com(device, 2, [])
        return defaults
    finally:
        audio.com(devices, 2, [])


def restore_setup_defaults(consume=False):
    if not AUDIO_BACKUP.is_file():
        return
    original = json.loads(AUDIO_BACKUP.read_text(encoding="utf-8"))
    devices = audio.enumerator()
    all_available = True
    policy = audio.instance("870AF99C-171D-4F9E-AF0D-E63DF40C2BC9", "F8679F50-850A-41CF-9C72-430F290290C8")
    try:
        for flow, role, endpoint in original:
            device = audio.default_device(devices, flow, role)
            if not device:
                continue
            try:
                if audio.device_id(device) == endpoint or not audio.is_voicemeeter(device, flow):
                    continue
                try:
                    saved = audio.find_device(devices, endpoint)
                except OSError:
                    all_available = False
                    print("A previous Windows sound device is missing. Reconnect it before reopening Voice Share.")
                    continue
                try:
                    state = audio.U()
                    audio.call(saved, 6, [c.POINTER(audio.U)], c.byref(state))
                    if state.value == 1:
                        audio.call(policy, 13, [audio.w.LPCWSTR, audio.I], endpoint, role)
                    else:
                        all_available = False
                        print("A previous sound device is disconnected. Reconnect it and rerun Voice Share.")
                finally:
                    audio.com(saved, 2, [])
            finally:
                audio.com(device, 2, [])
    finally:
        audio.com(policy, 2, [])
        audio.com(devices, 2, [])
    if consume and all_available:
        AUDIO_BACKUP.unlink()


def unpack_driver(destination):
    with zipfile.ZipFile(resource(DRIVER_ZIP)) as archive:
        with archive.open(DRIVER_FILE) as source, destination.open("wb") as target:
            shutil.copyfileobj(source, target)
    if hashlib.sha256(destination.read_bytes()).hexdigest() != DRIVER_SHA256:
        raise OSError("The bundled Voicemeeter installer did not pass its file integrity check.")


def install_driver():
    print("The driver comes from VB-Audio, https://www.voicemeeter.com.")
    print("Voicemeeter is donationware. Contributions are welcome.")
    print("Choose Install in the VB-Audio setup window. Windows will ask for administrator approval.")
    print("After setup finishes, restart Windows when you are ready.")
    if input("Press Enter to open VB-Audio setup, or type Q and press Enter to cancel: ").strip():
        return False
    AUDIO_BACKUP.write_text(json.dumps(default_endpoints()), encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="VoiceShare-Driver-") as temporary:
        installer = Path(temporary) / DRIVER_FILE
        unpack_driver(installer)
        env = os.environ.copy()
        env["VOICE_SHARE_DRIVER_SETUP"] = str(installer)
        try:
            powershell(r"""
$ErrorActionPreference = 'Stop'
$installer = $env:VOICE_SHARE_DRIVER_SETUP
$startup = [Environment]::GetFolderPath('Startup')
$startupLinks = @(Get-ChildItem -LiteralPath $startup -Filter '*.lnk' | Select-Object -ExpandProperty FullName)
try {
    $driver = Start-Process -FilePath $installer -Verb RunAs -PassThru -Wait
    if ($driver.ExitCode -ne 0 -and $driver.ExitCode -ne 3010) { exit $driver.ExitCode }
} finally {
    $shell = New-Object -ComObject WScript.Shell
    Get-ChildItem -LiteralPath $startup -Filter '*.lnk' | Where-Object { $_.FullName -notin $startupLinks } | ForEach-Object {
        $link = $shell.CreateShortcut($_.FullName)
        if ($link.TargetPath -match '\\VB\\Voicemeeter\\voicemeeter(?:_x64)?\.exe$') {
            Remove-Item -LiteralPath $_.FullName
        }
    }
}
""", env)
        finally:
            restore_setup_defaults()
    return (audio.INSTALL / "voicemeeter_x64.exe").is_file()


def create_shortcuts():
    env = os.environ.copy()
    env["VOICE_SHARE_APP_PATH"] = str(APP_EXE)
    powershell(r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
foreach ($folder in @([Environment]::GetFolderPath('DesktopDirectory'), [Environment]::GetFolderPath('Programs'))) {
    $shortcut = $shell.CreateShortcut((Join-Path $folder 'Voice Share for Bloodwar.lnk'))
    $shortcut.TargetPath = $env:VOICE_SHARE_APP_PATH
    $shortcut.WorkingDirectory = Split-Path -Parent $env:VOICE_SHARE_APP_PATH
    $shortcut.Description = 'Share your microphone and desktop sound in Bloodwar'
    $shortcut.Save()
}
""", env)


def install():
    if not getattr(sys, "frozen", False):
        raise OSError("Run the packaged Voice Share for Bloodwar Setup.exe to install.")
    APP_DIR.mkdir(parents=True, exist_ok=True)
    restore_setup_defaults()
    installed_driver = (audio.INSTALL / "voicemeeter_x64.exe").is_file()
    if Path(sys.executable).resolve() != APP_EXE.resolve():
        staged = APP_EXE.with_suffix(".exe.new")
        shutil.copyfile(sys.executable, staged)
        staged.replace(APP_EXE)
    create_shortcuts()
    if not installed_driver and not install_driver():
        print("Voice Share is installed. Run setup again to finish installing the audio driver.")
        return
    if not installed_driver:
        print("Installed. Restart Windows before using Voice Share for Bloodwar.")
    else:
        print("Installed. Open Bloodwar, then open Voice Share for Bloodwar from your desktop.")
    print("The launcher is also listed in the Start menu.")


def verify():
    sd, host = audio.wasapi()
    print(f"Windows WASAPI is available through PortAudio {sd.get_portaudio_version()[1]}.")
    print("Playback:", audio.normal_audio_name(0))
    print("Microphone:", audio.normal_audio_name(1))
    print("Virtual microphone:", audio.virtual_microphone_path())
    with tempfile.TemporaryDirectory(prefix="VoiceShare-Verify-") as temporary:
        unpack_driver(Path(temporary) / DRIVER_FILE)
    print("Embedded VB-Audio driver installer passed its integrity check.")


def run():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--install", action="store_true", help="install Voice Share for the current user")
    parser.add_argument("--check", action="store_true", help="check available devices and the embedded driver without sharing")
    args = parser.parse_args()
    is_setup = args.install or Path(sys.executable).stem.casefold().endswith(" setup")
    audio.check(audio.OLE.CoInitialize(None), "Initialize Windows audio")
    had_error = False
    try:
        if args.check:
            verify()
        elif is_setup:
            install()
        else:
            if not (audio.INSTALL / "voicemeeter_x64.exe").is_file():
                raise OSError("Run Voice Share for Bloodwar Setup.exe to install the VB-Audio driver.")
            restore_setup_defaults(consume=True)
            audio.main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        had_error = True
        print(f"Voice Share: {error}", flush=True)
        if args.check:
            raise SystemExit(1)
    finally:
        audio.OLE.CoUninitialize()
    if not args.check and (is_setup or had_error) and sys.stdin.isatty():
        try:
            input("Press Enter to close.")
        except EOFError:
            pass



if __name__ == "__main__":
    run()
