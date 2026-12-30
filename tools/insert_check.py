"""Phase 7 gate: phase 6's check, the tests, docs/polish.md ticked, printf specifiers, then the English build: every
redraw, movie and text bank is in every copy, and nothing outside the allowed files and byte ranges changed.

    python -X utf8 tools/insert_check.py
"""
import json
import re
import struct
import subprocess
import sys

import english
import extract
import gim
import romdiff
import sfo

ROOT = extract.ROOT
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import eboot_text  # noqa: E402
import fsts  # noqa: E402
import iso9660  # noqa: E402
import pidx  # noqa: E402

BOOT, EBOOT = build.SYS + "BOOT.BIN", build.SYS + "EBOOT.BIN"
IDX = build.USR + "FAFNIR.IDX"
PRINTF = re.compile(r"%[-+ #0-9.]*l?[a-zA-Z%]")


def disc(path):
    """{(container, member): plain bytes} of every file, archive member and bundle member."""
    out, dats, index = {}, {}, None
    with path.open("rb") as f:
        for name, lba, size, _ in iso9660.listing(f):
            f.seek(lba * 2048)
            data = f.read(size)
            if name == IDX:
                index = data
            elif name.endswith(".DAT"):
                dats[name.rsplit("/", 1)[1]] = data
            else:
                out["", name] = data
    # The game reads offsets from the IDX: each of its records must match the DAT it points into.
    records = pidx.index_records(index)
    for archive, data in dats.items():
        for name, off, size, _ in pidx.entries(data):
            assert struct.unpack_from("<II", index, records.pop((archive, name))) == (off, size), (archive, name)
            blob = data[off:off + size]
            if blob[:4] != b"FSTS":
                out[archive, name] = blob
                continue
            for i, (member, start, plain, stored, _) in enumerate(fsts.entries(blob)):
                new = fsts.decompress(blob[start:start + stored])
                assert len(new) == plain, (archive, name, member)
                out[f"{archive}:{name}#{i}", member] = new
    assert not records, f"IDX records without a file: {list(records)[:5]}"
    return out


def inside(old, new, spans, what):
    assert len(old) == len(new), f"{what}: {len(old)} -> {len(new)} bytes"
    errors, _ = romdiff.check(old, new, [range(lo, hi) for lo, hi in spans], [])
    assert not errors, f"{what}: {errors[:5]}"


def spans(name, old, new):
    """The byte ranges a changed file may differ in, as (old, new, ranges)."""
    if name.endswith(".fes"):  # the pool is rebuilt; before it only the pointers to it move
        pool, = struct.unpack_from("<H", old, 18)
        return old[:pool], new[:pool], [(p, p + 2) for s in extract.fes_slots(old) for p in s.ptr]
    if name == BOOT:
        ok = [(0xb959c, 0xb959c + 2 * 96)]  # ASCII (and \x7f) to glyph table
        ok += [(p, p + 4) for p in (0x56704, 0x565f8, 0x56664, 0x5669c)]  # glyph cell widths
        ok += [(p, p + 2) for p in (0x4582c, 0x457cc, 0x45d54, 0x45da0)]  # list layouts
        for pos, box, size, refs in eboot_text.slots(old):
            if box != "data":
                ok.append((pos, pos + size))
                ok += [(r, r + 4) if isinstance(r, int) else (r[1], r[1] + 2) for r in refs]
        return old, new, ok
    if name.endswith(".gim"):
        im = gim.parse(old)[0]
        rows = (im.h + 7) // 8 * 8 if im.swz else im.h
        ok = [(im.pix, im.pix + (im.w * im.bpp // 8 + 15) // 16 * 16 * rows)]
        if im.pal:
            fmt, count, _, off = im.pal
            ok.append((off, off + count * (4 if fmt == 3 else 2)))
        return old, new, ok
    if name.endswith("/fontlist.fnt"):  # the 24x24 cell of the unused slot
        row, col = divmod(4013 // 2, 20)
        start = (24 * row) * 240 + col * 12
        return old, new, [(start + y * 240, start + y * 240 + 12) for y in range(24)]
    if name == "/PSP_GAME/PARAM.SFO":  # the title and its length
        _, _, size, off, _ = sfo.read(old)["TITLE"]
        entry = 20 + 16 * list(sfo.read(old)).index("TITLE") + 4
        return old, new, [(off, off + size), (entry, entry + 4)]
    return None  # whole file replaced: PNGs and movies


def printf():
    for path in sorted((ROOT / "script").glob("*.json")):
        for row in json.loads(path.read_text("utf-8")):
            jp, en = PRINTF.findall(row["jp"]), PRINTF.findall(row["en"])
            assert not row["en"] or jp == en, f"{row['id']}: format codes {jp} -> {en}"


def image():
    want = english.replacements()
    built = build.build(replacements=want)
    old, new = disc(build.ISO), disc(built)
    assert old.keys() == new.keys(), "files appeared or vanished"
    changed = set()
    for key, data in new.items():
        name = key[1]
        if name == EBOOT:  # re-signed: build() has decrypted it back to the new BOOT.BIN
            continue
        if name in want:  # every copy carries the replacement
            assert data == want[name], f"{key}: not the English file"
            parts = spans(name, old[key], data)
            if parts:
                inside(*parts, str(key))
            changed.add(name)
        else:
            assert data == old[key], f"{key}: changed without a replacement"
    assert changed == set(want), f"replacements not on the disc: {sorted(set(want) - changed)[:5]}"
    same = [name for _, name in old if name in want and all(new[k] == old[k] for k in new if k[1] == name)]
    assert not same, f"replacements identical to the original: {same[:5]}"
    print(f"built {built.name}: {len(want)} files replaced in {sum(k[1] in want for k in new)} places, rest untouched")


def main():
    for tool in ("translate_check.py", "check.py"):
        if subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / tool)], cwd=ROOT).returncode:
            sys.exit(f"{tool} failed")
    assert "- [ ]" not in (ROOT / "docs/polish.md").read_text("utf-8"), "docs/polish.md has open items"
    printf()
    image()


if __name__ == "__main__":
    main()
