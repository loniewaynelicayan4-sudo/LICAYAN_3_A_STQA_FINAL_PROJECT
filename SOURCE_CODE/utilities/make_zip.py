"""Zip the submission folder using the required name. Set STUDENT_SECTION in config.py first."""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from config import config

if config.STUDENT_SECTION.strip().upper() == "SECTION":
    sys.exit("Set STUDENT_SECTION in config/config.py before zipping.")

SKIP = {"venv", ".venv", ".git", "__pycache__", ".pytest_cache"}
name = (f"{config.STUDENT_FAMILY_NAME}_{config.STUDENT_YEAR}_{config.STUDENT_SECTION}"
        "_STQA_FINAL_PROJECT")
top = ROOT.parent
target = top.parent / f"{name}.zip"
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(top.rglob("*")):
        if path.is_file() and not SKIP & set(path.parts):
            archive.write(path, Path(name) / path.relative_to(top))
print("Created", target)
