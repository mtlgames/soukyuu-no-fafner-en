"""build.py: rom/ ISO -> build/fafner_en.iso.

    python -X utf8 build.py

Refuses any dump other than the one in rom.sha1.
"""
import argparse
import sys
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

import pyeboot

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import fsts  # noqa: E402
import iso9660  # noqa: E402
import pidx  # noqa: E402

ISO = ROOT / "rom" / "Soukyuu no Fafner.iso"
OUT = ROOT / "build" / "fafner_en.iso"
USR = "/PSP_GAME/USRDIR/"
SYS = "/PSP_GAME/SYSDIR/"


def original_eboot(encrypted, boot):
    """Verify the ELF against BOOT.BIN and retain the original signed envelope for identity."""
    with TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "EBOOT.BIN", Path(tmp) / "EBOOT.ELF"
        src.write_bytes(encrypted)
        if not pyeboot.decrypt(str(src), str(dst)) or dst.read_bytes() != boot:
            raise ValueError("EBOOT.BIN does not decrypt to BOOT.BIN")
        return src.read_bytes()


def signed_eboot(elf):
    with TemporaryDirectory() as tmp:
        src, signed, check = (Path(tmp) / name for name in ("in.elf", "out.bin", "check.elf"))
        src.write_bytes(elf)
        pyeboot.sign(str(src), str(signed), "1")
        if not pyeboot.decrypt(str(signed), str(check)) or check.read_bytes() != elf:
            raise ValueError("edited EBOOT roundtrip failed")
        return signed.read_bytes()


def repack(replacements):
    """Read the verified disc, applying path-keyed changes to loose and bundled copies."""
    unused = set(replacements)

    def replace(path, original):
        unused.discard(path)
        return replacements.get(path, original)

    @cache
    def member(path, packed, size):
        matches = []
        plain = fsts.decompress(packed, matches=matches)
        if len(plain) != size or packed[:4] not in (fsts.MAGIC, fsts.STORED):
            raise ValueError(f"bad FSTS member: {path}")
        new = replace(path, plain)
        encoded = fsts.compress(new, stored=packed[:4] == fsts.STORED,
                                matches=matches if new == plain else None)
        if new == plain and encoded != packed:
            raise ValueError(f"FSTS identity failed: {path}")
        return encoded, len(new)

    def bundle(path, data):
        return fsts.repack(data, member)

    files = {}
    with ISO.open("rb") as disc:
        for path, lba, size, _ in iso9660.listing(disc):
            disc.seek(lba * 2048)
            files[path] = disc.read(size)
    files[SYS + "EBOOT.BIN"] = original_eboot(files[SYS + "EBOOT.BIN"], files[SYS + "BOOT.BIN"])
    if SYS + "BOOT.BIN" in replacements:
        elf = replace(SYS + "BOOT.BIN", files[SYS + "BOOT.BIN"])
        files[SYS + "BOOT.BIN"] = elf
        files[SYS + "EBOOT.BIN"] = signed_eboot(elf)
    for path in files:  # loose disc files: PARAM.SFO, ICON0.PNG, movies
        files[path] = replace(path, files[path])
    index = bytearray(files[USR + "FAFNIR.IDX"])
    records = pidx.index_records(index)
    for name in ("FAFNIR.DAT", "CHARA.DAT", "FILESET.DAT", "BTLCHR.DAT"):
        transform = bundle if name in ("FILESET.DAT", "BTLCHR.DAT") else replace
        files[USR + name] = pidx.repack(files[USR + name], name, index, records, transform)
    if records:
        raise ValueError(f"unmatched IDX entries: {list(records)[:5]}")
    if unused:
        raise ValueError(f"unknown member paths: {sorted(unused)}")
    files[USR + "FAFNIR.IDX"] = index
    member.cache_clear()
    return files


def build(out=OUT, *, replacements=None):
    check_rom.check()
    if out.exists() and out.samefile(ISO):
        raise ValueError("cannot overwrite the source ISO")
    out.parent.mkdir(parents=True, exist_ok=True)
    iso9660.patch(str(ISO), str(out), repack(replacements or {}))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--marker", action="store_true", help="stress text with stable IDs")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    if args.marker:
        import marker
        changes = marker.replacements()
    else:
        import english
        changes = english.replacements()
    print("built", build(args.out, replacements=changes))
