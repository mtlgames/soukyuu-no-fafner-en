"""Build a disposable relocation probe. Cold-boot it with warp.py run stage01.

The first line should end in an exclamation mark instead of a question mark.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import iso9660  # noqa: E402
import pidx  # noqa: E402

PROBE = ROOT / "work" / "qa" / "relocate" / "moved.iso"
SCRIPT = "data/script/stage01.fes"


def locate(iso):
    with iso.open("rb") as disc:
        lba, size = next((l, s) for p, l, s, _ in iso9660.listing(disc)
                         if p == build.USR + "FAFNIR.DAT")
        disc.seek(lba * 2048)
        data = disc.read(size)
    off, length = next((o, n) for p, o, n, _ in pidx.entries(data) if p == SCRIPT)
    return lba, off, data[off:off + length]


def main():
    old_lba, old_off, original = locate(build.ISO)
    script = bytearray(original)
    punctuation = script.index("かな？".encode("cp932") + b"\0") + 5
    script[punctuation] = 0x49  # 8148 -> 8149
    script.extend(bytes(2048))  # outgrow the slot, moving both the FES and its DAT
    build.build(PROBE, replacements={SCRIPT: bytes(script)})
    lba, off, moved = locate(PROBE)
    if old_lba == lba or old_off == off or moved != script:
        raise RuntimeError("probe was not relocated intact")
    # iso9660.patch leaves an orphaned copy of the original DAT. Poison its old script too.
    with PROBE.open("r+b") as disc:
        disc.seek(old_lba * 2048 + old_off)
        disc.write(bytes(len(original)))
    print(f"FAFNIR.DAT LBA {old_lba} -> {lba}, {SCRIPT} offset {old_off:#x} -> {off:#x}")
    print(PROBE)


if __name__ == "__main__":
    main()
