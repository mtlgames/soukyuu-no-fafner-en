"""The ADAPTER of tools/batches.py and the wrapping it shares with the build."""
import pytest

import build  # noqa: F401  puts tools/ on the path
import batches
import layout
import spread

FITS = " ".join(["word"] * 16)  # 8 words a line, two lines of 39 cells


@pytest.fixture(scope="module")
def entries():
    return batches.index()


def pick(entries, group):
    return next(e for e in entries.values() if batches.GROUP[e["id"]] == group)


def test_wrap_is_what_check_measures(entries):
    e = pick(entries, "dialogue")
    assert not batches.width_problems(e, FITS)
    assert batches.width_problems(e, FITS + " word")
    assert len(layout.wrap(FITS, "dialogue")) == 2


def test_button_symbols_take_two_cells():
    assert layout.cells("Press ○") == 8


def test_spread_reaches_repeats_only():
    def line(en):
        return {"speaker": "KAZ", "jp": "はい", "en": en}
    entries = {"a": line("Yes"), "b": line("Yes"), "c": line("Yeah")}
    assert spread.spread({"a": "Right"}, entries) == {"a": "Right", "b": "Right"}


def test_equipment_line_fits_its_buffer(entries):
    """0x47898 prints "#slot: weapon" into 32 bytes a line; one more letter runs into the next line."""
    longest = {g: max(len(e["en"]) for k, e in entries.items() if batches.GROUP[k] == g) for g in ("slot", "weapon")}
    assert len("#: ") + longest["slot"] + longest["weapon"] <= 31


def test_coverage_needs_a_report_on_the_present_text(entries, tmp_path):
    key, e = next((k, e) for k, e in entries.items() if k.startswith("eboot_") and e["en"])
    pairs = tmp_path / "x.txt.hashes"
    pairs.write_text(f"{key}\t{batches.digest(e['en'])}\n", "utf-8")
    assert key in batches.unreviewed(tmp_path)  # sent, no report yet
    (tmp_path / "x.md").write_text("### Assessment\nApproved\n", "utf-8")
    assert key not in batches.unreviewed(tmp_path)
    pairs.write_text(f"{key}\t{batches.digest(e['en'] + '!')}\n", "utf-8")
    assert key in batches.unreviewed(tmp_path)  # edited since


def test_stage_code_is_refused(entries):
    e = pick(entries, "dialogue")
    assert batches.width_problems(e, "It costs $1.")
    assert not batches.width_problems(e, "It costs one.")


def test_twins_share_barks_but_not_dialogue(entries):
    groups = {}
    for e in entries.values():
        if batches.GROUP[e["id"]] != "dialogue" and e["id"].startswith("s"):
            groups.setdefault(batches.twin_key(e), []).append(e["id"])
    ids = next(g for g in groups.values() if len(g) > 1)
    assert set(ids) <= set(batches.twins({ids[0]: "Hey!"}))
    talk = pick(entries, "dialogue")
    assert batches.twins({talk["id"]: "Hey!"}) == {talk["id"]: "Hey!"}
