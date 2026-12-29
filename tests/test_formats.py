"""Readers for the game's containers, against the dump (skipped without it)."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import fsts  # noqa: E402
import pidx  # noqa: E402

USR = ROOT / "work" / "iso" / "PSP_GAME" / "USRDIR"
needs_disc = pytest.mark.skipif(not (USR / "FILESET.DAT").exists(), reason="unpack the ISO into work/iso first")


def test_lzss_literals_and_match():
    # flags 0b0111: three literals, then 4 bytes from ring position 0xFEE (where "abc" was written)
    body = bytes([0x07]) + b"abc" + bytes([0xEE, 0xF1])
    data = fsts.MAGIC + struct.pack("<I", 7) + bytes(b ^ fsts.KEY for b in body)
    assert fsts.decompress(data) == b"abcabca"


def test_stored_entry():
    body = bytes(b ^ fsts.KEY for b in b"xyz")
    assert fsts.decompress(fsts.STORED + struct.pack("<I", 3) + body) == b"xyz"


@needs_disc
def test_index_agrees_with_archives():
    index = {(p, o, s) for p, o, s, _ in pidx.entries((USR / "FAFNIR.IDX").read_bytes())}
    for name in ("FAFNIR.DAT", "CHARA.DAT"):
        for path, off, size, _ in pidx.entries((USR / name).read_bytes()):
            assert (path, off, size) in index, path


@needs_disc
def test_every_fsts_entry_decompresses_to_its_size():
    d = (USR / "FILESET.DAT").read_bytes()
    _, off, size, _ = next(e for e in pidx.entries(d) if e[0] == "title")
    box = d[off:off + size]
    for name, start, plain, stored, _ in fsts.entries(box):
        assert len(fsts.decompress(box[start:start + stored])) == plain, name
