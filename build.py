"""Build the Windows installer and distribution ZIP with x64 Python, sounddevice and PyInstaller."""
from importlib import metadata
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parent
driver = Path(sys.argv[1]).resolve()
expected_hash = "ba0bc8246934ab8f057f5ab434d07ffdcbc309cfe66073af631a66f62eb1f0ad"
if driver.name.casefold() != "voicemeetersetup_v1134.zip" or hashlib.sha256(driver.read_bytes()).hexdigest() != expected_hash:
    raise SystemExit("Use the original VoiceMeeterSetup_v1134.zip package from VB-Audio.")
if sys.maxsize <= 2 ** 32:
    raise SystemExit("Build with 64-bit Python.")
notices = root / ".build" / "notices"
notices.mkdir(parents=True, exist_ok=True)
for package, source in [
    ("sounddevice", "licenses/LICENSE"), ("cffi", "licenses/LICENSE"),
    ("pyinstaller", "licenses/COPYING.txt"),
]:
    text = metadata.distribution(package).read_text(source)
    if not text:
        raise SystemExit(f"License missing for {package}.")
    (notices / f"{package}.txt").write_text(text, encoding="utf-8")
(notices / "Python.txt").write_bytes(Path(sys.base_prefix, "LICENSE.txt").read_bytes())
(notices / "PortAudio.txt").write_bytes((root / "PortAudio-LICENSE.txt").read_bytes())

env = dict(os.environ, VOICE_SHARE_DRIVER_ZIP=str(driver))
subprocess.run(
    [sys.executable, "-m", "PyInstaller", "--noconfirm", "--distpath", ".build/dist",
     "--workpath", ".build/work", "VoiceShare.spec"], cwd=root, env=env, check=True,
)
installer = root / ".build" / "dist" / "Voice Share for Bloodwar Setup.exe"
bundle = root / "Voice Share for Bloodwar.zip"
staging = bundle.with_suffix(".new.zip")
with zipfile.ZipFile(staging, "w", zipfile.ZIP_DEFLATED) as archive:
    archive.write(installer, installer.name)
    archive.write(root / "QUICK START.txt", "QUICK START.txt")
    for notice in sorted(notices.glob("*.txt")):
        archive.write(notice, f"Licenses/{notice.name}")
staging.replace(bundle)
print(f"Created {bundle} ({bundle.stat().st_size:,} bytes)")

