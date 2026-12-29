"""Phase 1 check: the claims in docs/re/ hold against the dump.

    python -X utf8 tools/recon_check.py
"""
import collections
import struct
import subprocess
import sys
from pathlib import Path

import check_rom
import fsts
import pidx

ROOT = Path(__file__).resolve().parents[1]
ISO = ROOT / "rom" / "Soukyuu no Fafner.iso"
USR = ROOT / "work" / "iso" / "PSP_GAME" / "USRDIR"
TEXT_TAGS = (0x0E, 0x0F, 0x11)


def fes_strings(d):
    """(code start, pool start, {pool offset: bytes of each Japanese string})."""
    code, pool = struct.unpack_from("<H", d, 0x0E)[0], struct.unpack_from("<H", d, 0x12)[0]
    out, pos = {}, pool
    for part in d[pool:].split(b"\0"):
        if part and max(part) >= 0x80:
            part.decode("cp932")
            out[pos - pool] = part
        pos += len(part) + 1
    return code, pool, out


def main():
    check_rom.check()
    for name in ("RE: archives.md", "RE: text.md", "RE: graphics.md"):
        assert (ROOT / "docs" / "re" / name[4:]).stat().st_size > 500, name
    if not (USR / "FILESET.DAT").exists():
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "iso9660.py"), "x", str(ISO),
                        str(ROOT / "work" / "iso")], check=True, stdout=subprocess.DEVNULL)

    read = {n: (USR / n).read_bytes() for n in ("FAFNIR.IDX", "FAFNIR.DAT", "CHARA.DAT", "FILESET.DAT", "BTLCHR.DAT")}
    index = {(p, o, s) for p, o, s, _ in pidx.entries(read["FAFNIR.IDX"])}
    for name in ("FAFNIR.DAT", "CHARA.DAT"):
        for path, off, size, _ in pidx.entries(read[name]):
            assert (path, off, size) in index, f"{name}: {path} differs from the index"

    totals = collections.Counter()
    for path, off, size, _ in pidx.entries(read["FAFNIR.DAT"]):
        if not path.endswith(".fes"):
            continue
        d = read["FAFNIR.DAT"][off:off + size]
        code, pool, strings = fes_strings(d)
        tagged = {v for i in range(code + 2, pool - 1, 2) for t, v in [struct.unpack_from("<HH", d, i - 2)]
                  if t in TEXT_TAGS}
        missing = set(strings) - tagged
        assert not missing, f"{path}: {len(missing)} strings without a reference"
        totals["files"] += 1
        totals["strings"] += len(strings)
    assert totals == {"files": 14, "strings": 7638}, totals

    for archive, member in (("FILESET.DAT", "title"), ("BTLCHR.DAT", "stage01")):
        off, size = next((o, s) for p, o, s, _ in pidx.entries(read[archive]) if p == member)
        box = read[archive][off:off + size]
        for name, start, plain, stored, _ in fsts.entries(box):
            assert len(fsts.decompress(box[start:start + stored])) == plain, f"{member}: {name}"
    print("recon ok:", dict(totals))


if __name__ == "__main__":
    sys.exit(main())
