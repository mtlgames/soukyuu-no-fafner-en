"""Copy review fixes to every line that repeats the same speaker, Japanese and English, for `batches.py fix`.

    python -X utf8 tools/spread.py IN.tsv OUT.tsv      rows: id<TAB>new English
"""
import sys
from pathlib import Path

import batches


def spread(new, entries):
    def key(e):
        return e.get("speaker"), e["jp"].replace("{br}", ""), e["en"]
    by_key = {key(entries[k]): en for k, en in new.items()}
    out = {**{k: by_key[key(e)] for k, e in entries.items() if key(e) in by_key}, **new}
    return {k: en for k, en in out.items() if en != entries[k]["en"]}


if __name__ == "__main__":
    fixes = {r[0]: r[1] for r in batches.read_tsv(Path(sys.argv[1]))}
    rows = spread(fixes, batches.index())
    Path(sys.argv[2]).write_text("".join(f"{k}\t{en}\n" for k, en in rows.items()), "utf-8", newline="\n")
    print(f"{len(fixes)} fixes, {len(rows)} rows")
