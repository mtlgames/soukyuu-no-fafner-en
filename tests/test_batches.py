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


APPROVED = "### Issues\n#### Critical\nNone.\n#### Important\nNone.\n#### Minor\nNone.\n### Assessment\n**Approved**\n"


def needs_fixes(item):
    return APPROVED.replace("#### Important\nNone.", f"#### Important\n{item}").replace("Approved", "Needs fixes")


@pytest.fixture
def line(entries, tmp_path):
    """(id, review(name, English, report or None), status() -> (unread, open finding)) of one line."""
    key, e = next((k, e) for k, e in entries.items() if k.startswith("eboot_") and e["en"])

    def review(name, en, report):
        (tmp_path / f"{name}.txt.hashes").write_text(f"{key}\t{batches.digest(en)}\n", "utf-8")
        if report:
            (tmp_path / f"{name}.md").write_text(report, "utf-8")

    def status():
        left, opened = batches.unreviewed(tmp_path)
        return key in left, key in opened
    return key, e["en"], review, status


def test_coverage_needs_a_report_on_the_present_text(line):
    key, en, review, status = line
    review("x", en, None)
    assert status() == (True, False)  # sent, no report yet
    review("x", en, APPROVED)
    assert status() == (False, False)
    review("x", en + "!", None)
    assert status() == (True, False)  # edited since


def test_finding_stays_open_until_a_later_review_clears_it(line):
    key, en, review, status = line
    finding = needs_fixes(f"- `{key}` - wrong\n  - `Right.`") + "\nReviewed at 2026-01-02T00:00:00Z\n"
    review("b", en, finding)
    assert status() == (False, True)
    review("c", en, APPROVED + "\nReviewed at 2026-01-01T00:00:00Z\n")
    assert status() == (False, True)  # an older approval doesn't clear it
    review("a", en, APPROVED + "\nReviewed at 2026-01-03T00:00:00Z\n")
    assert status() == (False, False)


def test_finding_on_replaced_text_does_not_block(line):
    key, en, review, status = line
    review("a", en + "!", needs_fixes(f"- {key} - wrong"))
    assert status() == (True, False)  # corrected, the new text not read yet
    review("b", en, APPROVED)
    assert status() == (False, False)


@pytest.mark.parametrize("report", [needs_fixes("None."), needs_fixes("- s99_dead - wrong"), needs_fixes("All is lost."),
                                    APPROVED.split("### Assessment")[0]])
def test_unusable_report_does_not_count(line, report):
    key, en, review, status = line
    review("a", en, report)
    assert status() == (True, False)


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
