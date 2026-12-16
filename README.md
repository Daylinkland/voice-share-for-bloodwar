# Voice Share for Bloodwar

A small Windows tool for Bloodwar voice calls.

It lets your friends in the call hear your voice and the sound from your computer.
The computer sound includes NVDA speech, incoming chat, and videos or music you play.

This is its own project. It is separate from the Large Number Reader NVDA add-on.
It is open source under the MIT licence (see `LICENSE`).

## Download

- File in this repository: [Voice Share for Bloodwar.zip](Voice%20Share%20for%20Bloodwar.zip)
- Direct link: https://github.com/Daylinkland/voice-share-for-bloodwar/raw/main/Voice%20Share%20for%20Bloodwar.zip

The ZIP file contains:

- `Voice Share for Bloodwar Setup.exe` - the setup program
- `QUICK START.txt` - short instructions
- `Licenses/` - licence texts for the parts used

SHA-256 of the ZIP: `32f2735dc18d622944e424c7198afb9a27f02f348d6b8996bc228bebf8b04573`

## About the antivirus warning

Some antivirus programs, including Windows Defender, may wrongly call
`Voice Share for Bloodwar Setup.exe` a virus. This is a false alarm.
The Setup file is not signed with a paid code-signing certificate, and it is
packed with PyInstaller. Antivirus programs often flag unsigned programs
built like this.

The full source code is in this repository, so anyone can read it or build
the program again by themselves. Get the file only from this page.

## What is in this repository

| File | What it is |
| --- | --- |
| `voice_share.py` | Main program: sets the microphone for Bloodwar, routes sound in VoiceMeeter, copies desktop sound. |
| `setup_voice_share.py` | Setup and start program: installs the VB-Audio driver on first run, makes the desktop and Start menu shortcuts, starts the sharing window. |
| `build.py` | Builds the Setup exe and the release ZIP with PyInstaller. |
| `VoiceShare.spec` | PyInstaller build settings. |
| `QUICK START.txt` | Instructions put inside the ZIP. |
| `PortAudio-LICENSE.txt` | PortAudio licence text. |
| `LICENSE` | MIT licence for this project. |
| `Voice Share for Bloodwar.zip` | Ready-to-use package for people who do not want to build it. |

## Requirements

- 64-bit Windows 11 on an Intel or AMD PC
- No Python install needed for the ready-made ZIP
- For running or building from source: 64-bit Python 3 for Windows

The setup includes Voicemeeter Standard 1.1.3.4 from VB-Audio (www.voicemeeter.com).
Voicemeeter is donationware. Contributions are welcome.

## Install (first time)

1. Extract the entire ZIP to a folder, then open `Voice Share for Bloodwar Setup.exe`.
2. If prompted, approve the official VB-Audio driver installation.
   Choose Install in its window, then restart Windows.
3. Open Bloodwar, then open Voice Share for Bloodwar from your desktop.
4. Press Enter to share voice and desktop sound.

## In the call

1. In Bloodwar, press Alt+V, wait a second, then press Alt+V again.
   This makes Bloodwar reopen its microphone.
2. If Bloodwar still uses the old microphone, rejoin the call once.

In the Voice Share window, type a number and press Enter:

| Key | Mode |
| --- | --- |
| 1 | Voice only |
| 2 | Desktop audio only |
| 3 | Voice and desktop audio |
| 4 | Selected app audio only |
| 5 | Voice and selected app audio |
| 0 | Stop and restore Bloodwar's previous microphone |
| Q | Stop and quit |

## Notes

- Desktop audio includes NVDA speech and incoming chat.
- To share only a video and your voice, choose mode 5.
  While the video plays, open Windows Settings > System > Sound > Volume mixer.
  Set the media app's output to Voicemeeter Input.
  Put it back on Default before you quit Voice Share.
- Quit with Q after use.
- If the window was closed by force and Bloodwar's microphone stays silent:
  reopen Voice Share while Bloodwar is running, select a mode, then press Q.
- After you switch headsets, choose your mode again.

## Build from source

Open a terminal in the folder with the source files.

1. Install 64-bit Python 3 for Windows.
2. Install the packages:

```
pip install pyinstaller sounddevice cffi
```

3. Download the official `VoiceMeeterSetup_v1134.zip` from VB-Audio
   (www.voicemeeter.com). `build.py` checks its SHA-256 hash.
4. Run the build, passing the path to that ZIP file:

```
python build.py path\to\VoiceMeeterSetup_v1134.zip
```

The build writes the Setup exe to `.build\dist\Voice Share for Bloodwar Setup.exe`
and the release ZIP to `Voice Share for Bloodwar.zip` in this folder.
The build also copies the licence texts for Python, PyInstaller, PortAudio,
sounddevice and cffi from the installed packages into the ZIP.

To run from the source files without building (Voicemeeter must already be
installed on the PC):

```
python setup_voice_share.py --check
python setup_voice_share.py
```

## Licence

MIT - see `LICENSE`. The Voice Share program is by Enzo Cerbo.
Licence texts for the included parts (Python, PortAudio, sounddevice, cffi, PyInstaller)
are in the `Licenses` folder inside the ZIP.
Voicemeeter is by VB-Audio. See www.voicemeeter.com.
