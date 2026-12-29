"""Check the marker transforms without using an emulator or the user's build directory."""
import json
import struct

import pytest

import build
import eboot_text
import extract
import insert
import marker


def test_font_pair():
    # Slot 4013 occupies bits 2 and 3 only, beside the existing slot 4012.
    a = bytes([0x55]) * 1002240
    b = insert.font(a)
    changed = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    assert changed
    for i in changed:
        assert (i // 240 // 24, i % 240 // 12) == divmod(4013 // 2, 20)
        assert (a[i] ^ b[i]) & 0x33 == 0


def test_elf_and_ascii():
    original = dict(extract.sources())["eboot"]
    rows = json.loads((build.ROOT / "script/eboot.json").read_text("utf-8"))
    values = {r["offset"]: text for r, text in marker.probes(rows)}
    new = insert.executable(original, values)
    assert len(new) == len(original)
    assert new[0xc1d58:] == original[0xc1d58:]
    refs = eboot_text.references(new)
    for row in rows:
        raw = values[row["offset"]].encode() + b"\0"
        for site in row["ptr"]:
            targets = [pos for pos, sites in refs.items() if site in sites]
            assert len(targets) == 1 and new.startswith(raw, targets[0]), row["id"]
    encoded = insert.encode("".join(chr(i) for i in range(32, 127)))
    assert b"<" not in encoded
    glyphs = {new[i:i + 2] for i in range(0xb9688, 0xbccd8, 2)}
    mapped = [new[0xb959c + 2 * (v-32):0xb959e + 2 * (v-32)] for v in encoded[:-1]]
    assert len(set(mapped)) == 95 and set(mapped) <= glyphs


def test_fes_relocation():
    data = dict(extract.sources())["stage14"]
    slots = list(extract.fes_slots(data))
    values = {s.offset: "Alpha" for s in slots if s.box != "data"}
    new = insert.stage(data, values)
    pool, = struct.unpack_from("<H", new, 18)
    for s in slots:
        raw = b"Alpha\0" if s.box != "data" else data[s.offset:s.offset+s.size]
        for pos in s.ptr:
            off, = struct.unpack_from("<H", new, pos)
            assert new.startswith(raw, pool + off)
    assert struct.unpack_from("<HH", new, 0x5050) == (10000, 10000)
    with pytest.raises(ValueError, match="u16"):
        insert.stage(data, dict.fromkeys(values, "x" * 200))
