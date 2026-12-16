"""Build the Windows installer and distribution ZIP with x64 Python, sounddevice and PyInstaller."""
from importlib import metadata
from pathlib import Path
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parent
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

subprocess.run(
    [sys.executable, "-m", "PyInstaller", "--noconfirm", "--distpath", ".build/dist",
     "--workpath", ".build/work", "VoiceShare.spec"], cwd=root, check=True,
)
installer = root / ".build" / "dist" / "Voice Share for Bloodwar Setup.exe"
bundle = root / "Voice Share for Bloodwar v2.zip"
staging = bundle.with_suffix(".new.zip")
with zipfile.ZipFile(staging, "w", zipfile.ZIP_DEFLATED) as archive:
    archive.write(installer, installer.name)
    for name in ("QUICK START.txt", "RESTORE WINDOWS AUDIO.cmd"):
        archive.write(root / name, name)
    for notice in sorted(notices.glob("*.txt")):
        archive.write(notice, f"Licenses/{notice.name}")
staging.replace(bundle)
print(f"Created {bundle} ({bundle.stat().st_size:,} bytes)")

