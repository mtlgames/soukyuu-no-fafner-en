"""Wrap English to the measured boxes (docs/boxes.tsv). batches.py and the build use the same function."""
import re

import marker

ROOT = marker.ROOT
WRAPPED = {"dialogue", "battle_text", "radio", "tutorial", "skill_detail", "weapon_detail", "message", "font_test"}


def limits():
    """{group: (cells per line, lines)}"""
    out = {}
    for line in (ROOT / "docs/boxes.tsv").read_text("utf-8").splitlines():
        if line and not line.startswith("#"):
            group, _, width, _, rows, _ = line.split("\t")
            out[group] = int(width), int(rows)
    return out


LIMITS = limits()


def cells(line):
    return sum(1 + (ch > "\xff") for ch in line)


def pack(words, width):
    lines = []
    for word in words:
        if lines and cells(lines[-1]) + 1 + cells(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def wrap(text, group):
    """Lines as drawn. Explicit \\n stays. The rest breaks at spaces, as evenly as the fewest lines allow."""
    if group not in WRAPPED:
        return text.split("\n")
    out = []
    for part in text.split("\n"):
        words = part.split(" ")
        width = LIMITS[group][0]
        lines = pack(words, width)
        while width > 1 and len(narrower := pack(words, width - 1)) == len(lines) and max(map(cells, narrower)) < width:
            width, lines = width - 1, narrower
        out += lines or [""]
    return out


def drawn(line, group):
    """These two panels leave out a weapon's hand and bracket (insert.COPY)."""
    return re.sub(r"^(Left|Right) | \(.*", "", line) if group in ("weapon_intel", "weapon_unlock") else line


def problems(text, group, fields=()):
    """Text over its box. fields: further groups that draw the same string."""
    out = []
    for name in (group, *fields):
        width, rows = LIMITS[name]
        lines = pack(text.split(" "), width) if name == "save_error" else wrap(text, group)  # the firmware wraps it
        lines = [drawn(line, name) for line in lines]
        if max(map(cells, lines)) > width:
            out.append(f"over the {width} cells of {name}")
        if len(lines) > rows:
            out.append(f"{len(lines)} lines, {name} holds {rows}")
    return out


if __name__ == "__main__":
    assert wrap("aa bb cc dd", "dialogue") == ["aa bb cc dd"]
    balanced = wrap("The quick brown fox jumps over the lazy dog again", "dialogue")
    assert len(balanced) == 2 and abs(len(balanced[0]) - len(balanced[1])) < 8, balanced
    assert wrap("a\nb", "dialogue") == ["a", "b"]
    assert problems("x" * 43, "dialogue") and not problems("x" * 42, "dialogue")
    assert not problems("Right Plasma Rifle", "weapon", ("weapon_intel",)) and problems("x" * 17, "weapon", ("weapon_intel",))
    print("ok")
