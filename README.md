# Voice Share for Bloodwar

A small Windows tool for Bloodwar voice calls.

It lets your friends in the call hear your voice and the sound from your computer.
The computer sound includes NVDA speech, incoming chat, and videos or music you play.

This is its own project. It is separate from the Large Number Reader NVDA add-on.

## Download

- File in this repository: [Voice Share for Bloodwar.zip](Voice%20Share%20for%20Bloodwar.zip)
- Direct link: https://github.com/Daylinkland/voice-share-for-bloodwar/raw/main/Voice%20Share%20for%20Bloodwar.zip

The ZIP file contains:

- `Voice Share for Bloodwar Setup.exe` - the setup program
- `QUICK START.txt` - short instructions
- `Licenses/` - licence texts for the parts used

SHA-256 of the ZIP: `32f2735dc18d622944e424c7198afb9a27f02f348d6b8996bc228bebf8b04573`

## Requirements

- 64-bit Windows 11 on an Intel or AMD PC
- No Python install needed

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

## Licence

The Voice Share program is by Enzo Cerbo.
Licence texts for the included parts (Python, PortAudio, sounddevice, cffi, pyinstaller)
are in the `Licenses` folder inside the ZIP.
Voicemeeter is by VB-Audio. See www.voicemeeter.com.
