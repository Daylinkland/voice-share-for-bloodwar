# Voice Share for Bloodwar

Share your microphone, desktop audio, or both in Bloodwar voice chat. Requires Windows 11 on a 64-bit Intel or AMD PC.

## If Windows audio went silent

Close Voice Share with **Q**, then **Enter**. In the extracted v2 ZIP, open **RESTORE WINDOWS AUDIO.cmd**. The tool can use the Windows devices saved by the original installer, or let you choose your regular speakers, headphones, or microphone. It runs without Bloodwar and without installing anything. If a single app is still silent, open Windows **Settings → System → Sound → Volume mixer** and set that app's output to **Default**. You can also pick your physical playback device under **Settings → System → Sound → Output**.

## Download

[Voice Share for Bloodwar v2.zip](Voice%20Share%20for%20Bloodwar%20v2.zip)

SHA-256 `82aa88354398e1a79760ae0f0ce019607497f9ab43de1e731cfa136f8a793c0f`

## Setup and sharing

1. Extract **Voice Share for Bloodwar v2.zip** and run **Voice Share for Bloodwar Setup.exe**.
2. Voice Share requires Voicemeeter Standard. If it is missing, get it from VB-Audio and verify that your normal Windows playback works after installation and restart. Voicemeeter is donationware. Contributions are welcome. [VB-Audio Voicemeeter](https://vb-audio.com/Voicemeeter/)
3. Open Bloodwar, then start **Voice Share for Bloodwar** from your desktop. Press **Enter** to share voice and desktop audio.
4. In Bloodwar, press **Alt+V**, wait a second, then press **Alt+V** again to refresh the microphone. If needed, rejoin the call once.

In Voice Share, type **1** for voice only, **2** for desktop only, **3** for both, **0** to stop, or **Q** to quit. Press **Enter** after your choice. Desktop mode includes screen-reader speech and incoming chat. Use **5** and route only your media app to **Voicemeeter Input** in Volume mixer to share a video plus your voice. Change the media app back to **Default** before quitting.

Version 2 installs the launcher per user. Start Voice Share from the desktop or Start menu when you need it. If Windows flags the unsigned launcher, stop and check its source and origin.

## Source code

Read the [v2 all-in-one source file](ALL%20SOURCE%20CODE%20-%20VOICE%20SHARE%20FOR%20BLOODWAR.txt) or [view it as raw text](https://raw.githubusercontent.com/Daylinkland/voice-share-for-bloodwar/main/ALL%20SOURCE%20CODE%20-%20VOICE%20SHARE%20FOR%20BLOODWAR.txt). The individual source and build files are also included.

To build v2 on Windows with 64-bit Python, run:

```powershell
python -m pip install pyinstaller sounddevice cffi
python build.py
```

The build writes **Voice Share for Bloodwar v2.zip** beside the source files. Third-party license notices are included in the ZIP.


## License

Voice Share for Bloodwar is distributed under the [MIT License](LICENSE).
