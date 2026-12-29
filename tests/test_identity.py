"""Phase 3 gate. Use the verified dump directly, never an old work/iso tree or build."""
import filecmp

import build
import fsts
import iso9660
import pidx


def test_identity(tmp_path):
    image = build.build(tmp_path / "identity.iso", replacements={})
    assert filecmp.cmp(build.ISO, image, shallow=False), "repacked ISO differs from original"


def test_lzss_new_data():
    # Zero history, literal groups, overlapping matches, full ring wrap and short final runs.
    for plain in (b"", b"x", b"xy", b"\0" * 18, b"abc" * 2000, bytes(range(256)) * 32 + b"xy"):
        assert fsts.decompress(fsts.compress(plain)) == plain
        assert fsts.decompress(fsts.compress(plain, stored=True)) == plain
    assert len(fsts.compress(b"abc" * 2000)) < 1024


def test_growing_bundle_updates_both_indexes():
    with build.ISO.open("rb") as disc:
        files = {}
        for path, lba, size, _ in iso9660.listing(disc):
            if path in (build.USR + "FAFNIR.IDX", build.USR + "FILESET.DAT"):
                disc.seek(lba * 2048)
                files[path] = disc.read(size)
    index = bytearray(files[build.USR + "FAFNIR.IDX"])
    original = files[build.USR + "FILESET.DAT"]
    target = "data/menu/title/ti_men7.gim"
    new = bytes(range(256)) * 128

    def member(path, packed, size):
        if path == target:
            return fsts.compress(new), len(new)
        return packed, size

    def edit(path, data):
        return fsts.repack(data, member) if path == "title" else data

    rebuilt = pidx.repack(original, "FILESET.DAT", index, pidx.index_records(index), edit)
    off, size = next((o, s) for p, o, s, _ in pidx.entries(rebuilt) if p == "title")
    assert off == len(original)
    assert size % 2048 == 0
    assert (off, size) in [(o, s) for p, o, s, _ in pidx.entries(index, flat=True) if p == "title"]
    bundle = bytes(rebuilt[off:off + size])
    start, length, stored = next((o, n, k) for p, o, n, k, _ in fsts.entries(bundle) if p == target)
    assert length == len(new)
    assert fsts.decompress(bundle[start:start + stored]) == new
