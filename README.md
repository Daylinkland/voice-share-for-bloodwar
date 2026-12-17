# I'M Screen Share for NVDA

Share your microphone, desktop audio, or both in Bloodwar and other voice-chat apps, using NVDA keyboard commands and spoken feedback.

Requires 64-bit Windows 10 22H2 or Windows 11, NVDA 2025.3 or later, and a separately installed copy of Voicemeeter Standard. Voicemeeter is donationware from [VB-Audio](https://vb-audio.com/Voicemeeter/). The add-on has no installer for Voicemeeter and adds no startup entries.

## Download

- [IM Screen Share NVDA - Windows 10.zip](IM%20Screen%20Share%20NVDA%20-%20Windows%2010.zip)
- [IM Screen Share NVDA - Windows 11.zip](IM%20Screen%20Share%20NVDA%20-%20Windows%2011.zip)

Both ZIP files contain the same add-on package, `IM Screen Share.nvda-addon`, version 1.0.1. Each ZIP has the SHA-256 hash `5ac3b02e808b2a442f11eb54338dc875de3645bedd244fbe79bee1ecefae63e5`.

## Install

1. Extract your Windows ZIP.
2. With NVDA running, open **IM Screen Share.nvda-addon**.
3. Accept the NVDA add-on prompt, then restart NVDA.
4. The add-on starts with sharing off. The Voicemeeter mixer runs in the background.

## Share

1. Open Bloodwar or another supported chat app. Join a voice call first.
2. Choose the app with **NVDA+Shift+0**, then press **NVDA+9** to start or stop sharing.
3. In Bloodwar, press **Alt+V**, wait a second, then press **Alt+V** again so the game reopens the microphone. Other apps may need their microphone set to Default or a rejoin of the call. If an app ignores the Windows input preference, select **Voicemeeter Out B1** inside that app while sharing, then return it to Default when finished.

## Keyboard commands

| Keys | Action |
| --- | --- |
| NVDA+9 | Toggle sharing. |
| NVDA+Shift+9 | Cycle microphone only, desktop audio only, and both. |
| NVDA+G / NVDA+Shift+G | Raise / lower the shared desktop volume. |
| NVDA+V / NVDA+Shift+V | Raise / lower the shared microphone volume. |
| NVDA+0 | Cycle microphones, including Windows default. |
| NVDA+Shift+0 | Cycle running supported apps. |
| NVDA+Minus | Cycle the local playback device used while sharing. |
| NVDA+Equals | Hear status and the two shared volumes. |

## Settings

Open NVDA menu, Preferences, Settings, **I'M Screen Share**. Choose a microphone, sharing mode, playback device, app, or the two outgoing volumes. Add other games by entering their exact executable names separated by commas. Bloodwar, Discord, TeamSpeak and Mumble are listed when running. Games that bypass the Windows app microphone preference may require manual input selection. Rebind shortcuts under Preferences, Input Gestures, **I'M Screen Share**.

Desktop mode sends sound only. It includes screen reader speech, notifications and incoming chat, which your friends may hear as an echo. **Follow Windows Playback** uses your usual headphones or speakers. A specific playback choice applies only during sharing, and the add-on restores the previous available device on stop. Shared volumes do not change how loud your own headphones or speakers are. Keep the previous desktop Voice Share controller closed while using the add-on.

## Source code

Read the [all-in-one source file](ALL%20SOURCE%20CODE%20-%20IM%20SCREEN%20SHARE%20NVDA.txt) or [view it as raw text](https://raw.githubusercontent.com/Daylinkland/voice-share-for-bloodwar/main/ALL%20SOURCE%20CODE%20-%20IM%20SCREEN%20SHARE%20NVDA.txt).

The `source` folder holds the files from inside `IM Screen Share.nvda-addon`:

- `manifest.ini` - add-on name, version and NVDA version range.
- `globalPlugins/imScreenShare/__init__.py` - NVDA commands, settings panel and engine control.
- `doc/en/readme.html` - the help file inside the add-on.
- `doc/en/QUICK START.txt` - quick start guide inside the add-on.
- `LICENSE` and `licenses/` - licence and third-party notices.

The add-on also contains `ScreenShareEngine.exe`, the audio engine. It is a compiled program, not source text. Its source comes from the earlier Voice Share engine, which is still in the git history of this repository.

To repackage the add-on, place the `source` files and `ScreenShareEngine.exe` in the same folder layout and ZIP them with the `.nvda-addon` file extension.

## License

I'M Screen Share is distributed under the [MIT License](source/LICENSE).
