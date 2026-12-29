"""Add to script/stage*.json what extraction leaves open: the event label (notes) and the narrow radio box.

    python -X utf8 tools/annotate.py        idempotent, English is kept
"""
import bisect
import json
import struct

import extract
import marker


def events(data):
    """[(code position, label)] in code order. The second word of an event record counts u16 words from the code."""
    n, table, code, pool = (struct.unpack_from("<H", data, pos)[0] for pos in (8, 12, 14, 18))
    out = []
    for i in range(n):
        label, start = struct.unpack_from("<2H", data, table + 4 * i)
        out.append((code + 2 * start, data[pool + label:data.index(0, pool + label)].decode("ascii")))
    return sorted(out)


def main():
    for bank, data in extract.sources():
        if not bank.startswith("stage"):
            continue
        path = extract.ROOT / f"script/{bank}.json"
        rows = json.loads(path.read_text("utf-8"))
        marker.battle_groups(data, rows)
        table = events(data)
        starts = [pos for pos, _ in table]
        assert starts[0] < rows[0]["ptr"][0]
        for row in rows:
            row["notes"] = table[bisect.bisect_right(starts, row["ptr"][0]) - 1][1]
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(bank, len({r["notes"] for r in rows}), "events with text")


if __name__ == "__main__":
    main()
