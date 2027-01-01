"""The phase 7 gate and the text rules it relies on: each kind of damage is refused on its own."""
import struct

import pytest

import build  # noqa: F401  puts tools/ on the path
import batches
import english
import extract
import insert
import insert_check
import iso9660
import marker_check


def record(name, lba, size, flags=0):
    raw = bytearray(33 + len(name) + (len(name) + 1) % 2)
    raw[0], raw[25], raw[32] = len(raw), flags, len(name)
    raw[2:10], raw[10:18], raw[33:33 + len(name)] = iso9660.both(lba), iso9660.both(size), name
    return bytes(raw)


@pytest.fixture
def images(tmp_path):
    """A tiny disc with files A and B, and a patched copy in which only A changed."""
    disc = bytearray(20 * 2048)
    pvd = 16 * 2048
    disc[pvd + 1:pvd + 6] = b"CD001"
    disc[pvd + 80:pvd + 88] = iso9660.both(20)
    disc[pvd + 156:pvd + 156 + 34] = record(b"\0", 17, 2048, 2).ljust(34, b"\0")
    entries = record(b"A;1", 18, 4) + record(b"B;1", 19, 4)
    disc[17 * 2048:17 * 2048 + len(entries)] = entries
    disc[18 * 2048:18 * 2048 + 4] = disc[19 * 2048:19 * 2048 + 4] = b"orig"
    source, built = tmp_path / "source.iso", tmp_path / "built.iso"
    source.write_bytes(disc)
    iso9660.patch(str(source), str(built), {"A": b"new!!"})
    return source, built


def test_extents_accepts_the_patch(images):
    insert_check.extents(*images, {"/A"})


@pytest.mark.parametrize("offset", [
    0x8028,           # volume identifier
    19 * 2048,        # an unchanged file
    18 * 2048 + 100,  # padding after the changed file
    17 * 2048 + 40,   # another directory record
])
def test_extents_refuses_a_stray_write(images, offset):
    source, built = images
    data = bytearray(built.read_bytes())
    data[offset] ^= 1
    built.write_bytes(data)
    with pytest.raises(AssertionError):
        insert_check.extents(source, built, {"/A"})


def test_damaged_signed_eboot_is_refused():
    elf = next(data for bank, data in extract.sources() if bank == "eboot")
    signed = bytearray(build.signed_eboot(elf))
    signed[0] ^= 1
    with pytest.raises(ValueError):
        build.original_eboot(bytes(signed), elf)


def test_wrong_final_pointer_is_refused():
    bank, src = next((b, d) for b, d in extract.sources() if b.startswith("stage"))
    texts = english.values(bank)
    new = bytearray(insert.stage(src, texts))
    marker_check.verify_pointers(bank, src, bytes(new), texts)
    site = next(s for s in extract.slots(bank, src) if s.box == "dialogue").ptr[0]
    struct.pack_into("<H", new, site, struct.unpack_from("<H", new, site)[0] + 2)
    with pytest.raises(AssertionError):
        marker_check.verify_pointers(bank, src, bytes(new), texts)


def test_code_patches_stay_clear_of_relocations():
    elf = next(data for bank, data in extract.sources() if bank == "eboot")
    # a jal to another function is relocated just like the old one
    code = {p for p, (old, new) in insert.COPY.items() if not old >> 26 == new >> 26 == 3}
    patched = {*code, *(p for p, _, _ in insert.PANEL)}
    assert not patched & {0x80 + offset for offset, _ in struct.iter_unpack("<II", elf[0xc2434:0x10603c])}


@pytest.fixture(scope="module")
def entries():
    return batches.index()


@pytest.mark.parametrize("key", ["eboot_ae9f4", "eboot_ae9fc", "eboot_aea38", "eboot_b2644", "eboot_b264c"])
def test_ui_mark_cannot_be_removed_or_swapped(entries, key):
    e = entries[key]
    mark, rest = e["en"][0], e["en"][1:]
    assert not batches.problems(e, e["en"], [])
    for damaged in (rest, ("!" if mark == "#" else "#") + rest):
        assert any("UI mark" in p for p in batches.problems(e, damaged, []))


def test_formatted_label_is_measured_with_the_longest_names(entries):
    e = entries["eboot_ada24"]
    assert not batches.problems(e, e["en"], [])
    assert any("battle_notice" in p for p in batches.problems(e, "Discarding %s and %s", []))


@pytest.mark.parametrize("key", ["eboot_ae8e8", "eboot_ae8f8"])
def test_type_names_fit_the_intel_column(entries, key):
    e = entries[key]
    assert "type_intel" in batches.EXTRA[e["id"]]
    assert not batches.problems(e, e["en"], [])
    assert any("type_intel" in p for p in batches.problems(e, e["en"] + "xx", []))


def test_box_rows_draw_labels_as_the_game_does(entries):
    rows = {r.split("\t")[0]: r.split("\t")[3] for r in insert_check.box_rows()}
    assert not any("%s" in en for en in rows.values())
    assert "at least 99999KB" in rows["eboot_b21c4"].replace(r"\n", " ")
