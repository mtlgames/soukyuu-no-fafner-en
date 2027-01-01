"""Walk the event code of a stage script op by op, and list which box each battle line is really drawn in.

    python -X utf8 tools/fescode.py      compare the `box` of every battle line in script/ with the code

Operand counts were measured by running each handler of the interpreter (0x585dc) with its calls stubbed. They hold
for this revision: the walk ends exactly at the asset table and meets every text operand, in all 14 stages.
"""
import json
import struct
import sys
from collections import Counter

import extract

OPERANDS = (2, 1, 1, 3, 3, 2, 1, 1, 1, 0, 0, 1, 0, 0, 1, 1, 2, 1, 0, 1, 1, 1, 1, 4, 3, 3, 2, 0, 0, 0, 0, 0,
            1, 0, 2, 0, 2, 0, 0, 0, 0, 0, 1, 1, 1, 2, 1, 1, 2, 2, 2, 3, 3, 3, 3, 3, 3, 1, 1, 1, 1, 2, 1, 1,
            1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1, 3, 3, 3, 0, 1, 3, 3, 1, 1, 1, 1, 1, 4, 4, 1, 1, 0, 1, 1)
CONDITIONS = (3, 4, 0x4E, 0x4F)  # operands: name, comparison, then as many values as the comparison takes
TWO_VALUES = (4, 5, 9, 10, 15, 16)
LISTS = (2, 0x4D)  # operands: name, count, then that many values
PORTRAIT, BATTLE = 0x17, 0x0F
NARROW = (12, 13)  # portrait layouts with the text beside the face, 24 letters a line


def ops(src):
    """(position, op) of every instruction, in code order."""
    pos, end = struct.unpack_from("<HH", src, 14)
    while pos < end:
        op, _, test = struct.unpack_from("<3H", src, pos)
        yield pos, op
        if op in CONDITIONS:
            words = 2 + (test > 0) + (test in TWO_VALUES)
        elif op in LISTS:
            words = 2 + test
        else:
            words = OPERANDS[op]
        pos += 2 + 2 * words
    assert pos == end, hex(pos)


def labels(src):
    """{code position: event name}"""
    events, code, _, pool = struct.unpack_from("<4H", src, 12)
    out = {}
    for pos in range(events, code, 4):
        name, at = struct.unpack_from("<HH", src, pos)
        out[code + 2 * at] = src[pool + name:src.index(0, pool + name)].decode("cp932")
    return out


def battle_lines(src):
    """(operand position, portrait layout or None, event) of each battle line. None: the event shows no portrait."""
    names, layout, event = labels(src), None, ""
    for pos, op in ops(src):
        if pos in names:
            layout, event = None, names[pos]
        if op == PORTRAIT:
            layout, = struct.unpack_from("<H", src, pos + 6)
        elif op == BATTLE:
            yield pos + 2, layout, event


def main():
    seen, odd = Counter(), []
    for bank, src in extract.sources():
        if bank.startswith("stage"):
            rows = json.loads((extract.ROOT / f"script/{bank}.json").read_text("utf-8"))
            rows = {r["ptr"][0]: r for r in rows if r["box"] in ("battle_text", "radio")}
            lines = {pos: rest for pos, *rest in battle_lines(src)}
            assert lines.keys() == rows.keys(), (bank, len(lines), len(rows))
            for pos, (layout, event) in lines.items():
                box = rows[pos]["box"]
                seen[box, layout] += 1
                if (layout in NARROW) != (box == "radio"):
                    odd.append((rows[pos]["id"], box, layout, event, rows[pos]["en"]))
    for key, n in seen.most_common():
        print(n, *key)
    for row in odd:
        print(*row, sep="\t")
    return bool(odd)


if __name__ == "__main__":
    sys.exit(main())
