"""Dump the original ISO to script/*.json. Existing translations are never overwritten."""
import argparse
import json
import re
import struct
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import check_rom
import eboot_text
import iso9660
import pidx
import sfo
from tbl import Table

ROOT = Path(__file__).resolve().parents[1]
ISO = ROOT / "rom/Soukyuu no Fafner.iso"
LANG = "en"
TABLES = {"cp932": Table.load(ROOT / "tbl/jp.tbl"), "utf-8": Table.load(ROOT / "tbl/utf8.tbl")}
TEXT_OPS = {14: "tutorial", 15: "battle_text", 17: "dialogue"}


def sources():
    check_rom.check()
    with ISO.open("rb") as disc:
        for path, lba, size, _ in iso9660.listing(disc):
            disc.seek(lba * 2048)
            if path == "/PSP_GAME/SYSDIR/BOOT.BIN":
                yield "eboot", disc.read(size)
            elif path == "/PSP_GAME/PARAM.SFO":
                yield "param", disc.read(size)
            elif path == "/PSP_GAME/USRDIR/FAFNIR.DAT":
                archive = disc.read(size)
                for name, start, length, _ in pidx.entries(archive):
                    if name.endswith(".fes"):
                        yield Path(name).stem, archive[start:start + length]


@dataclass
class Slot:
    offset: int
    size: int  # includes terminator and any alignment padding
    box: str
    ptr: list
    encoding: str = "cp932"
    voice: str = ""


def fes_slots(data):
    """Every pool member, including data needed to relocate the pool later."""
    assert data[:8] == b"FES 0.52" and data.endswith(b"\0")
    events, code, assets, pool, triggers = struct.unpack_from("<5H", data, 12)
    assert events + 4 * struct.unpack_from("<H", data, 8)[0] == code
    strings = {m.start(): m[0][:-1] for m in re.finditer(rb"[^\0]*\0", data[pool:])}
    refs = defaultdict(list)

    def words(start, end, step=2):
        for pos in range(start, end, step):
            yield pos, struct.unpack_from("<H", data, pos)[0]

    for pos, off in words(assets, triggers):
        refs[off].append(pos)
    assert list(refs) == list(strings)[:360]
    for pos, off in words(events, code, 4):
        refs[off].append(pos)
    # Trigger records name both events and actors. Signed area bounds are
    # also in this range (stage 14: +10000 happens to equal FRI_ESCAPE_KOYO).
    bounds = set()
    for pos, off in words(triggers, pool):
        if off == 7 and pos + 16 <= pool:
            x, y, right, top = struct.unpack_from("<4h", data, pos + 8)
            if x == y == -right == -top and x < 0:
                bounds.update(range(pos + 8, pos + 16, 2))
        if pos not in bounds and off >= 0x1106 and off in strings:
            refs[off].append(pos)

    # The compiler emits one new string per operand, in code order. Numeric
    # operands can coincide with pool offsets, even directly after a tag.
    # Require the right operand type AND a strictly increasing site.
    candidates = defaultdict(list)
    for pos, off in words(code + 2, assets):
        if off in strings and off not in refs:
            tag, = struct.unpack_from("<H", data, pos - 2)
            raw = strings[off]
            if not raw or not raw.isascii():
                valid = tag in TEXT_OPS
            elif b"-" in raw or raw == b"empty":
                valid = tag == 8 or (tag == 7 and raw.startswith(b"#"))
            else:
                valid = tag in (1, 4, 5, 9, 10, 16, 75, 76, 77, 78, 79, 80, 82, 96)
            if valid:
                candidates[off].append((pos, tag))
    previous = code
    voice = ""
    for off, raw in strings.items():
        box = "data"
        tag = None
        if off not in refs:
            options = [(pos, t) for pos, t in candidates[off] if pos > previous]
            assert len(options) == 1, (hex(off), raw, options)
            previous, tag = options[0]
            refs[off].append(previous)
            if raw and tag in TEXT_OPS:
                box = TEXT_OPS[tag]
        if box == "data":
            assert re.fullmatch(rb"[a-zA-Z0-9_#.-]*", raw), (hex(off), raw)
        yield Slot(pool + off, len(raw) + 1, box, refs[off], voice=voice if box != "data" else "")
        voice = raw.decode("ascii") if tag == 8 else ""
    assert refs.keys() == strings.keys()


def slots(bank, data):
    if bank == "eboot":
        for pos, box, size, refs in eboot_text.slots(data):
            yield Slot(pos, size, box, refs, "utf-8" if box == "firmware" else "cp932")
    elif bank == "param":
        fmt, length, size, pos, value = sfo.read(data)["TITLE"]
        assert fmt == 0x204 and length == len(value.encode()) + 1
        yield Slot(pos, size, "xmb", ["TITLE"], "utf-8")
    else:
        yield from fes_slots(data)


def decode(data, slot):
    table = TABLES[slot.encoding]
    text, used = table.decode(data, slot.offset)
    raw = data[slot.offset:slot.offset + slot.size]
    if used > slot.size or table.encode(text).ljust(slot.size, b"\0") != raw:
        raise ValueError(f"roundtrip failed at {slot.offset:#x}")
    return text.removesuffix("{end}")


def entries(bank, data, lang=LANG):
    for slot in slots(bank, data):
        text = decode(data, slot)
        if slot.box == "data":
            continue
        if bank.startswith("stage"):
            pool, = struct.unpack_from("<H", data, 18)
            key = f"s{bank[-2:]}_{slot.offset - pool:04x}"
        else:
            key = f"{bank}_{slot.offset:05x}"
        voice = slot.voice
        speaker = voice.split("-")[1] if voice.count("-") == 2 else ""
        yield {"id": key, "offset": slot.offset, "ptr": slot.ptr, "encoding": slot.encoding,
               "jp": text, lang: "", "max": slot.size - 1, "box": slot.box, "speaker": speaker,
               "voice": voice, "status": "todo", "notes": ""}


def dump(out):
    out.mkdir(parents=True, exist_ok=True)
    for bank, data in sources():
        path = out / f"{bank}.json"
        if path.exists():
            print("keeping", path)
            continue
        rows = list(entries(bank, data))
        with path.open("x", encoding="utf-8", newline="\n") as fp:
            json.dump(rows, fp, ensure_ascii=False, indent=1)
            fp.write("\n")
        print(path, len(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "script")
    dump(parser.parse_args().out)
