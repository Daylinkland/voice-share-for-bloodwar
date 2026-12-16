import os
from pathlib import Path

root = Path(SPECPATH)
driver = Path(os.environ["VOICE_SHARE_DRIVER_ZIP"])
analysis = Analysis(
    [str(root / "setup_voice_share.py")],
    pathex=[str(root)],
    excludes=["numpy"],
    datas=[(str(driver), "."), (str(root / ".build" / "notices"), "notices")],
)
analysis.binaries = [item for item in analysis.binaries if not item[0].lower().endswith("-asio.dll")]
bundle = PYZ(analysis.pure)
app = EXE(
    bundle, analysis.scripts, analysis.binaries, analysis.datas,
    name="Voice Share for Bloodwar Setup", console=True, upx=False,
)

