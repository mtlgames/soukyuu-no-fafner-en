"""build.py: rom/ ISO -> build/fafner_en.iso.

    python -X utf8 build.py

Refuses any dump other than the one in rom.sha1.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import iso9660  # noqa: E402

ISO = ROOT / "rom" / "Soukyuu no Fafner.iso"
OUT = ROOT / "build" / "fafner_en.iso"


def edits():
    """{path in the image: new bytes}. Empty until phase 3 adds the archive repack."""
    return {}


def build(out=OUT):
    check_rom.check()
    out.parent.mkdir(parents=True, exist_ok=True)
    iso9660.patch(str(ISO), str(out), edits())
    return out


if __name__ == "__main__":
    print("built", build())
