"""Phase 7 gate: phase 6's check, the tests, docs/polish.md ticked, printf specifiers, then the English build: every
redraw, movie and text bank is in every copy, and nothing outside the allowed files and byte ranges changed.

    python -X utf8 tools/insert_check.py
"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import batches
import english
import extract
import gim
import insert
import layout
import marker
import marker_check
import romdiff
import sfo
from skill import SCRIPTS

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
        ok += [(p, p + 2) for p, _, _ in insert.PANEL]  # list layouts
        ok += [(p, p + 4) for p in insert.COPY]  # string copies up to the NUL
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
    if name.endswith("/fontlist.fnt"):  # the 24x24 cells of the unused slot and of the moved punctuation
        starts = [24 * (i // 2 // 20) * 240 + i // 2 % 20 * 12 for i in (4013, *insert.SHIFT)]
        return old, new, [(at + y * 240, at + y * 240 + 12) for at in starts for y in range(24)]
    if name == "/PSP_GAME/PARAM.SFO":  # the title and its length
        _, _, size, off, _ = sfo.read(old)["TITLE"]
        entry = 20 + 16 * list(sfo.read(old)).index("TITLE") + 4
        return old, new, [(off, off + size), (entry, entry + 4)]
    return None  # whole file replaced: PNGs and movies


def extents(source, built, allowed):
    """Byte for byte: built equals source except the data of the `allowed` files (in place, or appended at the end),
    their directory records and the volume size."""
    def listing(path):
        with path.open("rb") as f:
            return {name: (lba, size, pos) for name, lba, size, pos in iso9660.listing(f)}

    def sectors(size):
        return (size + 2047) // 2048 * 2048

    old, new = listing(source), listing(built)
    assert old.keys() == new.keys(), "files appeared or vanished"
    end, total = source.stat().st_size, built.stat().st_size
    assert total % 2048 == 0 and total >= end, f"image size {end} -> {total}"
    free, writes, data = [], [], []  # (lo, hi) free to differ; (offset, bytes built must hold)
    writes.append((16 * 2048 + 80, iso9660.both(total // 2048)))
    for name in sorted(allowed):
        lba, size, pos = old[name]
        new_lba, new_size, new_pos = new[name]
        assert pos == new_pos, f"{name}: directory record moved"
        writes.append((pos + 2, iso9660.both(new_lba) + iso9660.both(new_size)))
        if new_lba == lba:
            assert sectors(new_size) <= sectors(size), f"{name}: grew over its neighbour"
            free.append((lba * 2048, lba * 2048 + sectors(size)))
        else:
            assert new_lba * 2048 >= end, f"{name}: moved inside the original image"
            free.append((new_lba * 2048, new_lba * 2048 + sectors(new_size)))
        data.append((new_lba * 2048 + new_size, free[-1][1]))  # sector padding
    skip = sorted(free + [(off, off + len(raw)) for off, raw in writes])
    assert all(a[1] <= b[0] for a, b in zip(skip, skip[1:])), "allowed extents overlap"
    with source.open("rb") as a, built.open("rb") as b:
        for off, raw in writes:
            b.seek(off)
            assert b.read(len(raw)) == raw, f"wrong bytes at {off:#x}"
        for lo, hi in data:
            b.seek(lo)
            assert not any(b.read(hi - lo)), f"data left after a file's end at {lo:#x}"
        at = 0
        for lo, hi in [*skip, (total, total)]:
            while at < lo:
                n = min(lo - at, 1 << 20)
                a.seek(at)
                b.seek(at)
                assert at + n <= end and a.read(n) == b.read(n), f"write outside the allowed extents near {at:#x}"
                at += n
            at = max(at, hi)


def text(new):
    """Final pointers reach the English, and no Japanese is left in the text regions or behind a pointer."""
    files = {name: data for (_, name), data in new.items()}
    count = sites = 0
    with TemporaryDirectory() as tmp:
        for bank, src in extract.sources():
            expected = english.values(bank)
            count += len(expected)
            if bank == "param":
                assert sfo.read(files["/PSP_GAME/PARAM.SFO"])["TITLE"][4] == expected[0x158]
                continue
            stage = bank.startswith("stage")
            data = files[f"data/script/{bank}.fes" if stage else BOOT]
            reached = marker_check.verify_pointers(bank, src, data, expected)
            sites += len(reached)
            ranges = [(lo, hi) for lo, hi, _ in reached]
            scanned = bytearray(data)
            if stage:  # the whole pool
                ranges.append((struct.unpack_from("<H", data, 18)[0], len(data)))
            else:  # every text slot of the original, and every pointer target
                ranges += [(pos, pos + size) for pos, box, size, _ in eboot_text.slots(src) if box != "data"]
                # Firmware strings are UTF-8 ("™" reads as a kanji in Shift-JIS): read them as such, then blank them.
                for lo, hi, encoding in reached:
                    if encoding == "utf-8":
                        assert not batches.JAPANESE.search(data[lo:hi].decode("utf-8")), f"Japanese at {lo:#x}"
                        scanned[lo:hi] = bytes(hi - lo)
            path, spans = Path(tmp) / bank, Path(tmp) / f"{bank}.ranges"
            path.write_bytes(scanned)
            spans.write_text("".join(f"{lo:x}-{hi - 1:x}\n" for lo, hi in ranges), encoding="utf-8")
            if subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/jp_left.py", str(path), "--sjis", "--kanji-runs",
                               "--min", "1", "--ranges", str(spans)]).returncode:
                sys.exit(f"Japanese left in {bank}")
    assert count == 8120, count
    print(f"{count} entries, {sites} pointer sites reach their text, no Japanese left", flush=True)


def box_rows():
    """The final English as drawn, one "id, group, jp, en" line per box, for boxes.py."""
    entries = [(path.stem, e) for path, _, es in batches.docs() for e in es]
    rows = {e["id"]: e for _, e in entries}
    # The firmware message is "%s%d%s": the head, the KB count (5 digits), the tail in the next row.
    joins = {"eboot_b21c4": "eboot_b2220", "eboot_b225c": "eboot_b22d0"}
    out = []
    for bank, e in entries:
        if e["id"] in joins.values():
            continue
        jp, en, group = e["jp"].replace("{br}", "\n"), e["en"], batches.GROUP[e["id"]]
        if e["id"] in joins:
            en, jp = en + "99999" + rows[joins[e["id"]]]["en"], ""
        if bank == "eboot":
            n = batches.INDEX[e["id"]]
            if n in batches.ARGS:
                en = (en % batches.longest_args(n)).lstrip("!#")
            else:
                en = marker.visible(en, n)
            jp = jp and marker.visible(jp, n)
        if group == "save_error":  # the firmware wraps it
            en = "\n".join(layout.pack(en.split(" "), layout.LIMITS[group][0]))
        elif group in layout.WRAPPED:
            en = "\n".join(layout.wrap(en, group))
        for i, field in enumerate((group, *batches.EXTRA[e["id"]])):
            key = e["id"] + (f"#{i + 1}" if i else "")
            text = layout.drawn(en, field).replace("\n", r"\n")
            out.append("\t".join((key, field, "" if i else jp.replace("\n", r"\n"), text)))
    return out


def boxes():
    """Every final line against its measured box and shot (docs/boxes.tsv, shots from tools/marker_check.py)."""
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "text.tsv"
        path.write_text("\n".join(box_rows()) + "\n", encoding="utf-8")
        if subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/boxes.py", str(path), str(ROOT / "docs/boxes.tsv"),
                           "--root", str(marker.PROOF)]).returncode:
            sys.exit("final text does not fit docs/boxes.tsv")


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
    build.original_eboot(new["", EBOOT], new["", BOOT])  # the signed EBOOT on the finished disc
    archives = {build.USR + a.split(":")[0] for a, name in new if a and name in want}
    loose = {name for a, name in new if not a and name in want}
    extents(build.ISO, built, loose | archives | {IDX, EBOOT})
    text(new)
    print(f"built {built.name}: {len(want)} files replaced in {sum(k[1] in want for k in new)} places, rest untouched")


def main():
    for tool in ("translate_check.py", "check.py"):
        if subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / tool)], cwd=ROOT).returncode:
            sys.exit(f"{tool} failed")
    assert "- [ ]" not in (ROOT / "docs/polish.md").read_text("utf-8"), "docs/polish.md has open items"
    printf()
    boxes()
    image()


if __name__ == "__main__":
    main()
