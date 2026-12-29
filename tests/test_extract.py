"""Phase 4. Re-read the verified ISO, independently scan it and check the saved source."""
import json
import re
import struct
from collections import Counter

import pytest

import build
import extract


@pytest.fixture(scope="module")
def original():
    return dict(extract.sources())


def test_script(original):
    banks = {"param", "eboot"} | {f"stage{i:02}" for i in range(1, 15)}
    assert original.keys() == banks
    seen = set()
    for bank, data in original.items():
        saved = json.loads((build.ROOT / "script" / f"{bank}.json").read_text("utf-8"))
        for row, fresh in zip(saved, extract.entries(bank, data), strict=True):
            # English, notes, status and layout budgets will change in later phases.
            for field in ("id", "offset", "ptr", "encoding", "jp", "voice"):
                assert row[field] == fresh[field], (bank, field, fresh["id"])
            assert row["id"] not in seen
            seen.add(row["id"])
            pos = row["offset"]
            end = data.index(b"\0", pos)
            encoded = extract.TABLES[row["encoding"]].encode(row["jp"] + "{end}")
            assert encoded == data[pos:end + 1]
            assert row["jp"] == data[pos:end].decode(row["encoding"]).replace("\n", "{br}")
    assert len(seen) == 8120
    assert "s01_111c" in seen


def test_every_fes_byte_and_reference(original):
    counts = Counter()
    total = 0
    for bank, data in original.items():
        if not bank.startswith("stage"):
            continue
        code, end, pool = struct.unpack_from("<3H", data, 14)
        original_pool = data[pool:]
        rebuilt = bytearray()
        used = set()
        previous = code
        slots = list(extract.fes_slots(data))
        for slot in slots:
            off = slot.offset - pool
            assert off == len(rebuilt)
            text = extract.decode(data, slot)
            raw = extract.TABLES["cp932"].encode(text + "{end}")
            rebuilt.extend(raw)
            counts[slot.box] += 1
            assert bool(raw.isascii()) == (slot.box == "data")
            assert slot.ptr
            for site in slot.ptr:
                assert site < pool and site not in used
                used.add(site)
                assert struct.unpack_from("<H", data, site)[0] == off
                if code <= site < end:
                    assert site > previous
                    previous = site
            if slot.box != "data":
                site, = slot.ptr
                assert code < site < end
                op, = struct.unpack_from("<H", data, site - 2)
                assert extract.TEXT_OPS[op] == slot.box
            if bank == "stage14" and off == 10000:
                assert text == "FRI_ESCAPE_KOYO"
                assert [p for p in slot.ptr if p >= end] == [0x537a]
        assert rebuilt == original_pool
        assert original_pool.count(0) == len(slots)
        total += len(rebuilt)
    assert total == 416529
    assert counts == {"data": 14746, "tutorial": 72, "battle_text": 4958, "dialogue": 2608}


def test_elf_slots_and_pointers(original):
    elf = original["eboot"]
    slots = list(extract.slots("eboot", elf))
    assert len(slots) == 482
    assert sum(s.size for s in slots) == 9124
    assert [s.offset for s in slots if s.box == "data"] == [0xafd24]
    assert sum(s.encoding == "utf-8" for s in slots) == 52
    assert sum(s.box == "choice" for s in slots) == 72
    refs = Counter()
    last = 0
    for slot in slots:
        pos = slot.offset
        assert pos >= last
        last = pos + slot.size
        assert extract.decode(elf, slot)
        assert slot.ptr
        base = 0x80 if pos < 0xb5100 else 0xb5100
        for ref in slot.ptr:
            if isinstance(ref, int):
                refs["word"] += 1
                assert base + struct.unpack_from("<I", elf, ref)[0] == pos
            else:
                refs["split"] += 1
                hi, lo = ref
                lui, = struct.unpack_from("<I", elf, hi)
                low, = struct.unpack_from("<I", elf, lo)
                assert lui >> 26 == 15
                assert low >> 26 == (35 if lo == 0x56158 else 9)  # digit table LW, otherwise ADDIU
                assert (lui >> 16) & 31 == (low >> 21) & 31
                assert base + ((lui & 0xffff) << 16) + struct.unpack_from("<h", elf, lo)[0] == pos
    assert refs == {"word": 495, "split": 84}


def test_elf_unmasked_scan(original):
    """Scan the whole loaded rodata/data, including glued text and table interiors."""
    elf = original["eboot"]
    covered = {i for slot in extract.slots("eboot", elf)
               for i in range(slot.offset, slot.offset + slot.size)}
    refs = extract.eboot_text.references(elf)
    words = {p for target in refs.values()
             for p in target if isinstance(p, int)}
    # Include short mixed strings like "%s：%s". Several float constants run
    # straight into a yes/no pair, so check that the Japanese suffix is covered.
    for i in refs:
        if not 0xa6ec0 <= i < 0xc1d58 or 0xb959c <= i < 0xbccd8 or i in covered:
            continue
        raw = elf[i:elf.index(b"\0", i)]
        try:
            text = raw.decode("cp932")
        except UnicodeDecodeError:
            continue
        if re.search("[　-ヿ！-｠]", text):
            assert raw.endswith("はい".encode("cp932")) and i + len(raw) - 4 in covered, hex(i)
    # Two consecutive kana/punctuation or UTF-8 CJK characters, at ANY byte alignment.
    runs = rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81[\x40-\xac]){2,}|(?:[\xe3-\xe9][\x80-\xbf]{2}){2,}"
    # Also single kanji and punctuation, even without a preceding NUL.
    wide = rb"(?=((?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+)\x00)"
    for start, stop in ((0xa6ec0, 0xb50e0), (0xb5100, 0xc1d58)):
        for m in re.compile(runs).finditer(elf, start, stop):
            i = m.start()
            if 0xb959c <= i < 0xbccd8 or 0xc14a0 <= i < 0xc18f0 or i == 0xb407f:
                continue  # font conversion and numeric lookup tables
            assert set(range(i, m.end())) <= covered, hex(i)
        for m in re.compile(wide).finditer(elf, start, stop):
            i, raw = m.start(), m[1]
            if i in covered or i in words or (len(raw) == 2 and i % 4):
                continue
            if 0xb959c <= i < 0xbccd8 or 0xc14a0 <= i < 0xc18f0:
                continue
            try:
                raw.decode("cp932")
            except UnicodeDecodeError:
                continue
            if i == 0xadece:  # last half of float 300.0 immediately before はい
                assert i + 2 in covered
                continue
            assert len(raw) == 4 and round(struct.unpack("<f", raw)[0], 4) in {
                -0.3, -1.2, 17.7, -17.7, 7.3, 4.7124, -4.8}, hex(i)


def test_dump_keeps_translations(tmp_path, monkeypatch, original):
    monkeypatch.setattr(extract, "sources", lambda: iter([("param", original["param"])]))
    out = tmp_path / "script"
    extract.dump(out)
    path = out / "param.json"
    path.write_text('[{"en": "existing translation"}]', encoding="utf-8")
    extract.dump(out)
    assert json.loads(path.read_text("utf-8")) == [{"en": "existing translation"}]
