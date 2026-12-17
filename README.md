# I'M Screen Share for NVDA

Share your microphone, desktop audio, or both in Bloodwar and other voice-chat apps, using NVDA keyboard commands and spoken feedback.

Requires 64-bit Windows 10 22H2 or Windows 11 and NVDA 2025.3 or later. The add-on includes the Voicemeeter Standard audio driver (version 1.1.3.4), so no separate Voicemeeter download is needed. Voicemeeter is donationware from [VB-Audio](https://www.voicemeeter.com/). Contributions are welcome.

## Download

- [IM Screen Share NVDA - Windows 10.zip](IM%20Screen%20Share%20NVDA%20-%20Windows%2010.zip)
- [IM Screen Share NVDA - Windows 11.zip](IM%20Screen%20Share%20NVDA%20-%20Windows%2011.zip)

Both ZIP files contain the same add-on package, `IM Screen Share.nvda-addon`, version 1.3.1. Each ZIP has the SHA-256 hash `c1a75bcb1e6092ca9262b79760b38eaa84e815db013ffff7fa28d56a11d8ed3e`.

## Install

1. Extract your Windows ZIP.
2. With NVDA running, open **IM Screen Share.nvda-addon**.
3. Accept the NVDA add-on prompt, then restart NVDA.
4. The add-on starts with sharing off. The Voicemeeter mixer runs in the background. The add-on adds no startup entries.

## Driver setup

If the driver is missing, press **NVDA+9** and choose **Yes** to open the included VB-Audio setup. You can also open it from NVDA menu, Preferences, Settings, **I'M Screen Share**, **Set up included VB-Audio driver**.

1. Approve the Windows administrator prompt.
2. Choose **Install** in the VB-Audio window.
3. Restart Windows when the setup asks.
4. Press **NVDA+9** again to check the virtual microphone and start sharing.

If an incomplete installation's setup window only offers **Remove**, restart after removing it and run setup again to choose Install. Already working driver installations are reused. If audio is silent after setup, select your usual speakers or headphones under Windows Settings, System, Sound, Output. The add-on checks your saved playback and microphone choices after the restart.

## Share

1. Open Bloodwar or another supported chat app. Join a voice call first.
2. Choose the app with **NVDA+Shift+0**, then press **NVDA+9** to start or stop sharing.
3. In Bloodwar, press **Alt+V**, wait a second, then press **Alt+V** again so the game reopens the microphone. Other apps may need their microphone set to Default or a rejoin of the call. If an app ignores the Windows input preference, select **Voicemeeter Out B1** inside that app while sharing, then return it to Default when finished.

## Quiet desktop audio

If friends say your desktop audio is quiet:

- In NVDA menu, Preferences, Settings, **I'M Screen Share**, set **Desktop volume for friends** to about 250 percent. Adjust it with **NVDA+G** or **NVDA+Shift+G**.
- Desktop sharing now goes up to 600 percent and limits loud peaks.
- Your own playback level stays on its normal controls.
- To turn up the whole incoming call in Bloodwar, press **Alt+Page Up** in the game. **Alt+Page Down** lowers it.
- If a friend's voice is clear but their desktop audio is quiet, ask them to raise the desktop setting in their own add-on.

## Louder microphone

- **NVDA+Alt+V** raises and **NVDA+Alt+Shift+V** lowers the microphone volume friends hear.
- Microphone volume goes from 0 to 400 percent.
- Use microphone or both mode. In desktop-only mode the microphone is off, and NVDA says so when you change the microphone volume.
- If the add-on cannot apply a volume change, it puts the old value back.

## Keyboard commands

| Keys | Action |
| --- | --- |
| NVDA+9 | Toggle sharing. |
| NVDA+Shift+9 | Cycle microphone only, desktop audio only, and both. |
| NVDA+G / NVDA+Shift+G | Raise / lower the shared desktop volume. Steps are 5 percent up to 150 percent, then 25 percent up to 600 percent. |
| NVDA+Alt+V / NVDA+Alt+Shift+V | Raise / lower the shared microphone volume. Steps are 10 percent up to 150 percent, then 25 percent up to 400 percent. |
| NVDA+0 | Cycle microphones, including Windows default. |
| NVDA+Shift+0 | Cycle running supported apps. |
| NVDA+Minus | Cycle the local playback device used while sharing. |
| NVDA+Equals | Hear status and the two shared volumes. |

## Settings

Open NVDA menu, Preferences, Settings, **I'M Screen Share**. Choose a microphone, sharing mode, playback device, app, or the two outgoing volumes. Desktop volume for friends goes from 0 to 600 percent. Microphone volume goes from 0 to 400 percent. The panel also has the **Set up included VB-Audio driver** button. Add other games by entering their exact executable names separated by commas. Bloodwar, Discord, TeamSpeak and Mumble are listed when running. Games that bypass the Windows app microphone preference may require manual input selection. Rebind shortcuts under Preferences, Input Gestures, **I'M Screen Share**.

Desktop mode sends sound only. It includes screen reader speech, notifications and incoming chat, which your friends may hear as an echo. **Follow Windows Playback** uses your usual headphones or speakers. A specific playback choice applies only during sharing, and the add-on restores the previous available device on stop. Shared volumes do not change how loud your own headphones or speakers are. Keep the previous desktop Voice Share controller closed while using the add-on.

## Changes in version 1.3.1

- The setup now opens the VB-Audio window and tells you to choose **Install** there. Before, NVDA said setup would install on its own.
- After setup, restart Windows, then press **NVDA+9** to check the Voicemeeter microphone. NVDA says if the driver is ready, missing or incomplete.
- If the VB-Audio setup closes without installing, NVDA tells you to open setup again and choose **Install**.
- If the VB-Audio setup only offers **Remove**, remove the incomplete driver, restart Windows, then run setup again and choose **Install**.
- The settings button label is now "Set up included VB-Audio driver", with the S as the access key.

## Changes in version 1.3.0

- Shared microphone volume now goes up to 400 percent (was 150 percent).
- The microphone volume keys are now **NVDA+Alt+V** and **NVDA+Alt+Shift+V** (were NVDA+V and NVDA+Shift+V).
- The microphone volume steps are 10 percent up to 150 percent, then 25 percent up to 400 percent.
- NVDA now says when you change microphone volume in desktop-only mode, because the microphone is off then.
- If the add-on cannot apply a volume change, it puts the old value back.

## Changes in version 1.2.0

- Shared desktop volume now goes up to 600 percent (was 150 percent).
- The default desktop volume is now 100 percent (was 75 percent).
- Loud desktop peaks are limited at high levels.
- NVDA+G and NVDA+Shift+G change the desktop volume by 5 percent up to 150 percent, then by 25 percent up to 600 percent.
- The help file and quick start have a new section about quiet desktop audio.

## Changes in version 1.1.0

- The add-on now includes the Voicemeeter Standard 1.1.3.4 setup, so you do not need a separate download.
- NVDA+9 offers to install the driver on first use if it is missing.
- A **Set up included VB-Audio driver** button is in the add-on settings.
- After a driver setup, NVDA checks and restores your usual Windows audio devices.

## Source code

Read the [all-in-one source file](ALL%20SOURCE%20CODE%20-%20IM%20SCREEN%20SHARE%20NVDA.txt) or [view it as raw text](https://raw.githubusercontent.com/Daylinkland/voice-share-for-bloodwar/main/ALL%20SOURCE%20CODE%20-%20IM%20SCREEN%20SHARE%20NVDA.txt).

The `source` folder holds the text files from inside `IM Screen Share.nvda-addon`:

- `manifest.ini` - add-on name, version and NVDA version range.
- `globalPlugins/imScreenShare/__init__.py` - NVDA commands, settings panel, driver setup and engine control.
- `doc/en/readme.html` - the help file inside the add-on.
- `doc/en/QUICK START.txt` - quick start guide inside the add-on.
- `LICENSE` and `licenses/` - licence and third-party notices.

The add-on also contains two binary files that are not source text:

- `globalPlugins/imScreenShare/ScreenShareEngine.exe` - the audio engine. Its source comes from the earlier Voice Share engine, which is still in the git history of this repository.
- `globalPlugins/imScreenShare/VoicemeeterSetup_v1134.zip` - the VB-Audio Voicemeeter Standard 1.1.3.4 setup, included unchanged from VB-Audio.

To repackage the add-on, place the `source` files and the two binary files in the same folder layout and ZIP them with the `.nvda-addon` file extension.

## License

I'M Screen Share is distributed under the [MIT License](source/LICENSE). Voicemeeter is made by VB-Audio and has its own terms.
