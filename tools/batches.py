"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500]   work/tl/bNNN.tsv and build/terms_bNNN.txt for untranslated JP
    python -X utf8 tools/batches.py check [bNNN ...] [--overflow-out FILE]   a batch's output; with no batch, all
                                                          shipped English; FILE: only the lines over their box, for
                                                          a fit agent to shorten and `fix` to apply
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite]   check, then write the English into script/
    python -X utf8 tools/batches.py fix FILE [--dry] [--since PAIRS]   review fixes, id<TAB>English rows from any
                                                          batches: check, then overwrite (--dry: check only); --since:
                                                          skip and list rows whose English changed after that pairs file
                                                          (default: the work/review/ one FILE is named after, as
                                                          fix_b012.tsv for b012.txt; `--since none` turns it off)
    python -X utf8 tools/batches.py lint                  whole script: check, and every JP line has English or a
                                                          script/keep_jp.txt line "id reason" (the one-command check)
    python -X utf8 tools/batches.py pairs bNNN ... --out FILE [--lang2 FIELD]   reviewer pairs file, +-2 context lines;
                                                          --lang2 also lists each entry's FIELD (the existing translation)
                                                          instead of bNNN: a script file's name (eboot), or todo for the
                                                          lines coverage lists
    python -X utf8 tools/batches.py coverage              lines whose present English no report has read, or has a
                                                          Critical or Important finding no later report cleared
    python -X utf8 tools/batches.py chapters [--synopsis docs/synopsis.md] [--out work/qa/story/chapters]
                                                          one story-pass file per chapter, in story order
    python -X utf8 tools/batches.py fit "text" [--box GROUP | --id ID]   width per line against that box's limit;
                                                          --id: that entry's limit and every check, as check runs them
    python -X utf8 tools/batches.py terms                 names and term families in 2+ batches missing from glossary.md

Copied from the skill's assets/batches.py. Fit the ADAPTER section to this game's text format; the rest is shared.
tests/test_batches.py covers the ADAPTER: wrapping, twins, codes. English is stored unwrapped; layout.py breaks lines.
Batch TSV: id, speaker, form, limit, JP. Output: work/tl/bNNN.out.tsv, id<TAB>English, every id once, same order
(or bNNN.out.json, one {"id": "English"} object in the same order).
"""
import csv
import functools
import hashlib
import layout
import marker
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TL = ROOT / "work/tl"
SCRIPT = ROOT / "script"
GLOSSARY = ROOT / "glossary.md"
MAX_ENTRIES = 180
JAPANESE = re.compile(r"[぀-ヿ一-鿿]")
BLANK = " 　"

# ---- ADAPTER: this game's text format ----
TOKEN = re.compile(r"\{[^}\n]*\}")  # control codes and placeholders; must survive translation
FREE = {"{br}"}  # layout codes the English may place freely; one ending in ":" frees every argument ("{pause:")
VARIABLE = r"%s"  # a name the game draws
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdiouxXeEfgGs]")  # sprintf'd text: EN keeps JP's conversions in order
HONORIFICS = {"さん": "-san", "くん": "-kun", "ちゃん": "-chan"}  # per the glossary ruling, e.g. {"先生": "-sensei", "さん": "-san"}; empty if honorifics are dropped
NEWLINE = "\\n"  # how the script writes a line break inside en, e.g. "[nl]"
PADS = set()  # codes that draw a blank cell (e.g. "[F4]"): placed freely, and count as blanks in the leading-blank check
LISTS = set()  # box groups whose line breaks separate records (place lists, "NAME LVn" rows): EN keeps JP's line count
# script/*.csv and *.tsv: this game's header name for each field; a file without the id and jp columns
# (a name map, a lookup table) is not script and is skipped.
COLUMNS = {"id": "id", "jp": "jp", "en": "en", "max": "max", "speaker": "speaker", "box": "box", "dup": "dup"}
ENTRIES = "entries"  # script/*.json: a list of entries, or an object holding it under this key ("strings"); an object
# without the key (a width table) is skipped

_KEY = {}  # id(entry) -> (entry, its key): id, or file:id when the id repeats across script files; holding the
# entry keeps its id from being reused by another dict


def docs():
    """(path, doc, entries) per script file (JSON list / {"entries": [...]}, or CSV/TSV with COLUMNS);
    entries hold id, jp, en, and optionally speaker, box, max, dup."""
    loaded = []
    for path in sorted(p for ext in ("json", "csv", "tsv") for p in SCRIPT.rglob(f"*.{ext}")):
        if path.suffix == ".json":
            doc = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and ENTRIES not in doc:  # a config beside the script (yggdra's windows.json)
                continue
            entries = doc[ENTRIES] if isinstance(doc, dict) else doc
        else:
            with open(path, encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f, **dialect(path))
                doc = {"fields": reader.fieldnames or [], "rows": list(reader)}
            if COLUMNS["id"] not in doc["fields"] or COLUMNS["jp"] not in doc["fields"]:
                continue
            entries = []
            for row in doc["rows"]:
                e = {k: row[c] for k, c in COLUMNS.items() if c in row and row[c] is not None}
                e.setdefault("en", "")
                if "max" in e:
                    e["max"] = int(e["max"]) if e["max"].strip().isdigit() else 0
                e["_row"] = row  # merge writes the English back here
                entries.append(e)
        loaded.append((path, doc, entries))
    files = Counter(i for _, i in {(p.stem, e["id"]) for p, _, es in loaded for e in es})  # files each id is in
    for path, doc, entries in loaded:
        for n, e in enumerate(entries):
            _KEY[id(e)] = (e, f"{path.stem}:{e['id']}" if files[e["id"]] > 1 else e["id"])
            GROUP[e["id"]] = box = marker.group(e, n) if path.stem == "eboot" else e["box"]
            # a pair, "(両)", is only named in battle: the Intel and unlock panels name each of its weapons
            EXTRA[e["id"]] = marker.fields(e, n) if path.stem == "eboot" and "(両)" not in e["jp"] else []
            if path.stem == "eboot":
                INDEX[e["id"]] = n
    yield from loaded


SPEAKERS = {"SOU": "Soshi", "KAZ": "Kazuki", "MYA": "Maya", "KOU": "Koyo", "MAM": "Mamoru", "SAK": "Sakura",
            "KEN": "Kenji", "SYO": "Shoko", "CAN": "Canon", "FMI": "Fumihiko", "MIT": "Michio", "YKI": "Yukie",
            "YMI": "Yumiko", "YOJ": "Yoji", "YOK": "Yoko", "TMT": "Tamotsu", "TBA": "Tsubaki", "CHO": "Chocolat (dog)",
            "SLA": "soldier", "NSB": "soldier", "BAK": "?"}
GROUP = {}  # id -> layout group of docs/boxes.tsv
EXTRA = {}  # id -> other groups that draw the same string
INDEX = {}  # eboot id -> row number in script/eboot.json

# What each %s of a formatted executable label can receive, as rows of eboot.json. The longest is measured.
WEAPONS = (*range(0x9e, 0xc7), 0x1dc)  # names only: descriptions have {br} and are skipped
UNITS = (*range(0x2, 0xe), 0xf0)
SLOTS = range(0x100, 0x107)
SKILLS = range(0x28, 0x3e)
ARGS = {0xe7: ((*WEAPONS, *UNITS),), 0xe8: (WEAPONS,), 0xe9: (WEAPONS, WEAPONS), 0x115: (range(0x10f, 0x113),),
        0x117: ((*WEAPONS, *SKILLS),), 0x121: (SLOTS, WEAPONS), 0x122: (SLOTS, WEAPONS), 0x124: (UNITS,),
        0x125: (SLOTS, WEAPONS), 0x146: (SKILLS,)}
BUFFERS = {0xe7: 64, 0xe8: 64, 0xe9: 64}  # bytes with the NUL: sp+0 up to the saved locals at sp+0x40 (0x39f6c)


@functools.cache
def executable_rows():
    return json.loads((SCRIPT / "eboot.json").read_text("utf-8"))


def longest_args(n):
    """The longest English each %s of executable row n can receive."""
    rows = executable_rows()
    return tuple(max((rows[i]["en"] for i in pool if "{br}" not in rows[i]["jp"]), key=len) for pool in ARGS[n])


def formatted_problems(entry, en):
    """A label over its box or buffer once the game fills in the longest names."""
    n = INDEX.get(entry["id"])
    if n not in ARGS or en.count("%s") != len(ARGS[n]):  # a lost %s is its own problem
        return []
    args = longest_args(n)
    full = en % args
    group = GROUP[entry["id"]]
    out = [f"{p} with {args}" for p in layout.problems(full.lstrip("!#"), group)]
    if len(full.encode("cp932")) + 1 > BUFFERS.get(n, 1 << 16):
        out.append(f"{len(full) + 1} bytes with {args}, the buffer holds {BUFFERS[n]}")
    return out


def twin_key(e):
    """Battle barks repeat across stages: one translation per speaker, text, event and box. Talk scenes stay apart."""
    if e["id"].startswith("s") and GROUP[e["id"]] == "dialogue":
        return e["id"]
    return e.get("speaker"), e["jp"], e.get("notes"), GROUP[e["id"]]


def twins(new):
    """new, plus the same English for every twin of its entries that new doesn't name."""
    by_key, out = {}, dict(new)
    every = [e for _, _, entries in docs() for e in entries]
    for e in every:
        if entry_key(e) in new:
            by_key.setdefault(twin_key(e), new[entry_key(e)])
    for e in every:
        if entry_key(e) not in new and twin_key(e) in by_key:
            out[entry_key(e)] = by_key[twin_key(e)]
    return out


def dialect(path):
    """TSV is plain tabs: csv's default quoting ate a quote opening a field (guardian: `"I'm starving!" she laughed`
    lost both quotes) and doubled the rest on write. CSV keeps standard quoting."""
    return dict(delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None) if path.suffix == ".tsv" else dict(delimiter=",")


def write_doc(path, doc):
    if path.suffix == ".json":
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, doc["fields"], lineterminator="\n", **dialect(path))
        w.writeheader()
        w.writerows(doc["rows"])


def needs_english(entry):
    """Only JP holding Japanese is "untranslated": codes and blanks ("[color][var][end]", 40 rows in tybo) or text
    already in English ("THE END") would be re-queued forever and fail lint. Add this game's non-text kinds here."""
    return bool(JAPANESE.search(TOKEN.sub("", entry.get("jp") or ""))) and not entry.get("en")


def group_of(entry):
    """Entries with the same value stay in one batch: fragments of one sentence, split around a drawn number."""
    return entry.get("dup") or entry["id"]


def entry_key(entry):
    """id; id@addr when the extractor records one; file:id when the id repeats across script files."""
    if "addr" in entry:
        return f"{entry['id']}@{entry['addr']}"
    known = _KEY.get(id(entry))
    return known[1] if known and known[0] is entry else entry["id"]


def limit_label(entry):
    return "{}x{}".format(*layout.LIMITS[GROUP[entry["id"]]])


def lines(en, group="dialogue"):
    """The English as the box shows it, one string per line. The build wraps it the same way (layout.py)."""
    return layout.wrap(TOKEN.sub("", en.replace(NEWLINE, "\n")), group)


def width_problems(entry, en):
    """Over the box, or a FES substitution code ($1, %1: 0x56244)."""
    out = layout.problems(en.replace(NEWLINE, "\n"), GROUP[entry["id"]], EXTRA.get(entry["id"], ()))
    if entry["id"].startswith("s") and re.search(r"[$%]\d", en):
        out.append("$ or % before a digit is a code in the stage scripts")
    return out


def story(synopsis):
    """[(chapter, [entries in story order])]: each `## heading` of the synopsis with a `scripts: GLOB ..` line (globs
    under script/, in story order). Replace when chapters split inside one script file or follow a route table."""
    out, heading = [], None
    for line in synopsis.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()  # "Who is who" has no scripts line: no empty chapter to review
        elif heading and line.lower().startswith("scripts:"):
            out.append((heading, []))
            for g in line.split(":", 1)[1].split():
                for path in sorted(SCRIPT.glob(g)):
                    doc = json.loads(path.read_text(encoding="utf-8"))
                    out[-1][1].extend(doc[ENTRIES] if isinstance(doc, dict) else doc)
    return out


TABLES = []  # the project's .tbl files (HEX=glyph lines), relative to the repo: their glyphs count as encodable
_glyphs = None


def encodable(char):
    """ASCII, or a glyph in TABLES (a heart, "‼"); replace for an encoding a .tbl doesn't describe."""
    global _glyphs
    if _glyphs is None:
        _glyphs = {line.split("=", 1)[1] for t in TABLES for line in (ROOT / t).read_text(encoding="utf-8").splitlines()
                   if "=" in line and not line.startswith("#")}
    return " " <= char <= "~" or char in "○×△□＠™"  # trademark: ＠ in the game's font, ™ in the firmware's
# ---- end of ADAPTER ----


def kind(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング, くも isn't in ぼくも."""
    jp = jp.replace(" / ", "")
    if term not in jp:  # past 512 terms re's cache overflows and every call compiles: lint took minutes
        return False
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if (a == 0 or kind(jp[a - 1]) != kind(term[0])) and (b == len(jp) or kind(jp[b]) != kind(term[-1])):
            return True
    return False


def glossary():
    """[(JP forms, EN forms, avoid forms)] from glossary.md's | JP | EN | max | notes | Avoid | tables. The
    "## Phrasing (from play)" table (| Avoid | Prefer | why | from |, humanqa.py rule) gives ([], [prefer], avoid):
    no JP form, so its Avoid applies to every line."""
    rows = []
    if not GLOSSARY.exists():
        return rows
    phrasing = False
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            phrasing = line.strip() == "## Phrasing (from play)"
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if phrasing:
            if line.startswith("|") and cells[0] not in ("Avoid", "") and not set(cells[0]) <= set("-: "):
                rows.append(([], [cells[1]] if len(cells) > 1 and cells[1] else [],
                             [x.strip() for x in cells[0].split("/") if x.strip()]))
            continue
        if line.startswith("|") and len(cells) >= 2 and cells[0] not in ("JP", "") and not set(cells[0]) <= set("-: "):
            # commas too: "Bran, Plann" read as one form never matched, so the Avoid check passed silently
            avoid = [x.strip() for x in re.split(r"[/,]", cells[4]) if x.strip()] if len(cells) > 4 else []
            rows.append(([x.strip() for x in cells[0].split("/")], [x.strip() for x in cells[1].split("/")], avoid))
    return rows


def problems(entry, en, terms):
    """Every rule, on one line of English."""
    jp = entry["jp"]
    if not en.strip():
        return ["empty English"] if TOKEN.sub("", jp).strip(BLANK) else []  # blank padding stays blank
    out = []
    plain = TOKEN.sub("", en)
    if JAPANESE.search(plain):
        out.append("Japanese left in the English")
    if bad := sorted({c for c in plain if not encodable(c) and c != "\n" and not JAPANESE.match(c)}):
        out.append(f"unencodable characters {bad}")
    padded = [TOKEN.sub(lambda m: " " if m[0] in PADS else m[0], t) for t in (jp, en)]
    # PADS count only as leading: a centring pad code; trailing pads of a fixed-width field are the build's job
    for side, cut, (j, e) in (("leading", str.lstrip, padded), ("trailing", str.rstrip, (jp, en))):
        if cut(j, BLANK) != j and cut(e, BLANK) == e:  # a pad the layout needs was lost; an added one centres
            out.append(f"{side} blank differs from the JP")
    if re.search(r"\\u[0-9a-fA-F]{4}", en) or "\t" in en:
        out.append("escape sequence or tab in the English")
    # beet: descs padded with spaces to a measured wrap of 36 split words in a box that wraps at 38
    if re.search(r" {3,}", plain.strip(BLANK)) and not re.search(f"[{BLANK}]{{2,}}", jp):
        out.append("run of spaces inside the English (padding to force a wrap? use the line-break code)")
    want = Counter(t.lower() for t in TOKEN.findall(jp) if not free(t))  # [color 0f] == [color 0F]
    have = Counter(t.lower() for t in TOKEN.findall(en) if not free(t))
    if want != have:
        out.append(f"control codes differ: JP {dict(want)} EN {dict(have)}")
    # only where the JP has conversions: elsewhere an English "100%" is plain text (guardian, printed by shot)
    if (fmt := [c[-1] for c in PRINTF.findall(jp)]) and fmt != [c[-1] for c in PRINTF.findall(en)]:
        out.append(f"printf conversions differ: JP {fmt} EN {[c[-1] for c in PRINTF.findall(en)]}")
    if (mark := jp[:1]) in ("!", "#") and en[:1] != mark:  # draw-mode prefixes of the equipment panel
        out.append(f"UI mark {mark!r} must lead the English")
    out += formatted_problems(entry, en)
    if re.search(VARIABLE + r"(st|nd|rd|th)\b", en):
        out.append('ordinal suffix after a variable (write "No. [var]")')
    jp_plain = TOKEN.sub("", jp)
    en_terms = " ".join(TOKEN.sub(lambda m: " " if free(m[0]) else m[0], en).replace(NEWLINE, " ").split()).lower()
    for jps, ens, avoid in terms:
        hit = any(has_term(jp_plain, j) for j in jps)
        if hit and not any(" ".join(e.split()).lower() in en_terms for e in ens):
            out.append(f"glossary: {jps[0]} -> {ens[0]}")
        # only where the JP names the term: "Gang" the English word is no misspelt Gangr (gloria-union-en)
        if not jps:  # a Phrasing rule from play: any case, phrases that start or end in punctuation too
            out += [f"phrasing Avoid: {a}" + (f" (prefer {ens[0]})" if ens else "") for a in avoid
                    if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", en, re.I)]
            continue
        out += [f"glossary Avoid: {a}" for a in avoid if (hit or not any(jps)) and re.search(rf"\b{re.escape(a)}\b", en)]
    # only right after a glossary name: お疲れさん, みなさん, 許さん are no honorifics (52 false hits on guardian);
    # a glossary row for name + honorific (a title: 海賊王様 | Pirate King) rules that pair itself
    names = [j for jps, _, _ in terms for j in jps]
    for jp_form, en_form in HONORIFICS.items():
        if any(n + jp_form in jp_plain and n + jp_form not in names for n in names) and en_form.lower() not in en.lower():
            out.append(f"honorific {jp_form} needs {en_form}")
    if entry.get("box") in LISTS and len(lines(en)) != len(lines(jp)):  # a reflow joined records: blank rows in game
        out.append(f"list has {len(lines(en))} lines, JP {len(lines(jp))}")
        return out + width_problems(entry, en)
    return out + width_problems(entry, en)  # layout.wrap balances the lines, so no stub check


def free(token):
    return token == NEWLINE or token in FREE or token in PADS or any(f.endswith(":") and token.startswith(f) for f in FREE)


def index():
    result = {}
    for _, _, entries in docs():
        for e in entries:
            key = entry_key(e)
            if key in result:
                raise ValueError(f"duplicate batch key {key!r}: repeated within one file: supply a unique addr or adapt entry_key")
            result[key] = e
    return result


def read_tsv(path):
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def split(size):
    """Numbers on from the last batch and leaves out ids already batched, so a repeat run can't duplicate work."""
    index()  # reject ambiguous ids before writing any batches
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    groups = {}
    every = [e for _, _, entries in docs() for e in entries]
    seen = {twin_key(e) for e in every if entry_key(e) in taken}
    for entries in [every]:
        for e in entries:
            if needs_english(e) and entry_key(e) not in taken and twin_key(e) not in seen:
                seen.add(twin_key(e))
                groups.setdefault(group_of(e), []).append(e)
    batches, cur, chars = [], [], 0
    for group in groups.values():
        c = sum(len(TOKEN.sub("", e["jp"])) for e in group)
        if cur and (chars + c > size or len(cur) + len(group) > MAX_ENTRIES):
            batches.append(cur)
            cur, chars = [], 0
        cur += group
        chars += c
    if cur:
        batches.append(cur)
    terms = glossary()
    for batch in batches:
        n += 1
        name = f"b{n:03d}"
        path = TL / f"{name}.tsv"
        if path.exists():
            sys.exit(f"{path} already exists")
        rows = [f"{entry_key(e)}\t{SPEAKERS.get(e['speaker'], e['speaker'])}\t{e['notes'] or GROUP[e['id']]}\t"
                f"{limit_label(e)}\t{e['jp'].replace('{br}', ' / ')}" for e in batch]
        path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        jps = " ".join(TOKEN.sub("", e["jp"]) for e in batch)
        used = [(j, ens[0]) for jpl, ens, _ in terms for j in jpl if has_term(jps, j)]
        # the user's phrasing rulings (glossary Phrasing table): every batch, checked by check
        never = [f"never write\t{a}" + (f"  (write: {ens[0]})" if ens else "") for jpl, ens, av in terms if not jpl
                 for a in av]
        (ROOT / f"build/terms_{name}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                      + "".join(f"{x}\n" for x in never)
                                                      or "(no glossary terms in this batch)\n", encoding="utf-8", newline="\n")
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def read_out(batch):
    """[(id, English)] from bNNN.out.tsv, else bNNN.out.json ({"id": "English"}); [] when neither exists."""
    tsv, js = TL / f"{batch}.out.tsv", TL / f"{batch}.out.json"
    if tsv.exists():
        return [(r[0], "\t".join(r[1:])) for r in read_tsv(tsv)]
    if not js.exists():
        return []
    rows = list(json.loads(js.read_text(encoding="utf-8")).items())
    if bad := [k for k, v in rows if not isinstance(v, str)]:
        sys.exit(f"{js}: values must be strings: {bad[:8]}")
    return rows


def check_batch(batch, entries, terms):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = read_out(batch)
    bad = []
    if [r[0] for r in rows] != want:
        got = [r[0] for r in rows]
        dup = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.append(f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                   f"duplicate {dup[:8]} (order must match too)")
    for eid, en in rows:
        if eid in entries:
            bad += [f"{eid}: {p}: {en!r}" for p in problems(entries[eid], en, terms)]
    return bad, dict(rows)


def merge(new, overwrite):
    """Refuses to replace different English unless told to, before anything is written."""
    new = twins(new)
    if not overwrite:
        for _, _, entries in docs():
            for e in entries:
                if entry_key(e) in new and e.get("en") and e["en"] != new[entry_key(e)]:
                    sys.exit(f"{e['id']} would lose {e['en']!r}: pass --overwrite if that is meant")
    changed = 0
    for path, doc, entries in docs():
        touched = False
        for e in entries:
            if entry_key(e) in new and e.get("en") != new[entry_key(e)]:
                if "_row" in e:
                    e["_row"][COLUMNS["en"]] = new[entry_key(e)]
                else:
                    e["en"] = new[entry_key(e)]
                    if "status" in e:  # a format without the field doesn't get one per merged entry
                        e["status"] = "done"
                touched = True
                changed += 1
        if touched:
            write_doc(path, doc)
    print(f"merged: {changed} entries changed")


def check_all(entries, terms, strict):
    """All shipped English; strict (lint) also fails JP with no English unless script/keep_jp.txt lists it."""
    bad = [f"{i}: {p}: {e['en']!r}" for i, e in entries.items() if e.get("en") for p in problems(e, e["en"], terms)]
    if strict:
        path = SCRIPT / "keep_jp.txt"
        rows = [line.split(None, 1) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        keep = {r[0] for r in rows if r and not r[0].startswith("#")}
        bad += [f"keep_jp.txt: {r[0]}: no reason" for r in rows if len(r) == 1 and not r[0].startswith("#")]
        bad += [f"{i}: no English (if meant, add `{i} <reason>` to script/keep_jp.txt)" for i, e in entries.items()
                if needs_english(e) and i not in keep and e["id"] not in keep]
    print(f"{len(entries)} entries, {len(bad)} problems")
    print("\n".join(bad[:200]))
    return 1 if bad else 0


def overflow(path, rows, entries):
    """id, limit, problem, JP, English for each line over its box: the fit agent's whole input, nothing that fits."""
    out = [f"{i}\t{limit_label(entries[i])}\t{'; '.join(w)}\t{entries[i]['jp']}\t{en}" for i, en in rows
           if i in entries and en and (w := width_problems(entries[i], en))]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(r + "\n" for r in out), encoding="utf-8", newline="\n")
    print(f"{len(out)} lines over their box to {path}")


def digest(en):
    return hashlib.sha1(en.encode("utf-8")).hexdigest()[:10]


def stale(rows, since):
    """Rows whose English changed after the pairs file `since` was written (script first, else the batch output it
    showed), and the fresh rest; a row the pairs file didn't cover counts as fresh."""
    seen = dict(r[:2] for r in read_tsv(ROOT / f"{since}.hashes"))
    now = {k: v for p in existing() for k, v in read_out(p.stem)}
    now.update((k, e["en"]) for k, e in index().items() if e.get("en"))
    old = [r for r in rows if r[0] in seen and now.get(r[0], "") != r[1] and digest(now.get(r[0], "")) != seen[r[0]]]
    return old, [r for r in rows if r not in old]


def reviewed(name):
    """The pairs file a fix file's name points to (fix_b012.tsv -> work/review/b012.txt), or None: story, polish and
    term fixes come from no pairs file and are never held back."""
    stems = [p.name[:-len(".txt.hashes")] for p in (ROOT / "work/review").glob("*.txt.hashes")]
    hits = [s for s in stems if re.search(rf"(?<![A-Za-z0-9]){re.escape(s)}(?![A-Za-z0-9-])", Path(name).stem)]
    return f"work/review/{max(hits, key=len)}.txt" if hits else None


def flagged(report, ids):
    """{id: finding} of a report's Critical and Important sections; None for a report that can't be trusted: no
    assessment, one that is neither Approved nor explained by a finding, or a finding that names none of ids."""
    parts = re.split(r"^#+ *(\w+).*\n", report, flags=re.M)
    sections = dict(zip(parts[1::2], parts[2::2]))
    out = {}
    for name in ("Critical", "Important"):
        body = sections.get(name, "").strip()
        if re.fullmatch(r"\W*(none\W*)?", body, re.I):
            continue
        for item in re.split(r"^(?:[-*]|\d+\.) +", body, flags=re.M):  # an indented suggestion stays with its finding
            # shortcut: a context line named beside a reviewed one isn't held (its English isn't in ids): store context
            # digests too if a finding ever names one that is no twin of the reviewed line
            named = [i for i in re.findall(r"\w+(?:[:@]\w+)*", item) if i in ids]
            if item.strip() and not named:
                return None
            out.update((i, " ".join(item.split())) for i in named)
    verdict = sections.get("Assessment", "")
    return out if out or re.match(r"\W*Approved\b", verdict) else None


def reviews(folder=None):
    """(lines read, {line: open finding}), a line being (twin key, digest of its English): a finding stays open on that
    text until a later report reads the same text and doesn't repeat it. Order: review.py's stamp, unstamped first."""
    key = {entry_key(e): twin_key(e) for _, _, entries in docs() for e in entries}
    stamped = []
    for path in (folder or ROOT / "work/review").glob("*.txt.hashes"):
        report = path.with_name(path.name.replace(".txt.hashes", ".md"))
        if report.exists():
            text = report.read_text("utf-8")
            stamp = re.search(r"^Reviewed at (\S+)$", text, re.M)
            stamped.append((stamp[1] if stamp else "", path.name, dict(read_tsv(path)), text))
    read, opened = set(), {}
    for _, name, rows, text in sorted(stamped, key=lambda r: r[:2]):
        found = flagged(text, rows)
        if found is None:
            print(f"{name.removesuffix('.txt.hashes')}.md: no usable assessment, not counted")
            continue
        seen = {(key[i], d) for i, d in rows.items() if i in key}
        read |= seen
        opened = {k: v for k, v in opened.items() if k not in seen}
        opened.update(((key[i], rows[i]), text) for i, text in found.items() if i in key)
    return read, opened


def unreviewed(folder=None):
    """(lines whose present English no report has read, {line: finding still open on its present English})."""
    read, opened = reviews(folder)
    now = {entry_key(e): (twin_key(e), digest(e["en"])) for _, _, entries in docs() for e in entries if e.get("jp")}
    return [i for i, k in now.items() if k not in read], {i: opened[k] for i, k in now.items() if k in opened}


def pairs(names, out, lang2=None):
    """Reviewer pairs file: `>> id | JP` / EN for each batch entry, neighbours within 2 lines as context.
    EN is the batch output until the script holds something newer: after a merge and fixes the output is old text."""
    want, new = set(), {}
    left, opened = unreviewed()
    banks = {path.stem: {entry_key(e) for e in entries if e.get("jp")} for path, _, entries in docs()}
    for b in names:
        if b == "todo" or b in banks:
            want |= {*left, *opened} if b == "todo" else banks[b]
            continue
        want |= {r[0] for r in read_tsv(TL / f"{b}.tsv")}
        made = max((f.stat().st_mtime for f in TL.glob(f"{b}.out.*")), default=0)
        new.update((k, (v, made)) for k, v in read_out(b))
    text, english = [], {}
    for path, _, entries in docs():
        keys, edited = [entry_key(e) for e in entries], path.stat().st_mtime
        for k, e in zip(keys, entries):
            v, made = new.get(k, ("", 0))
            english[k] = v if v and (made >= edited or not e.get("en")) else e.get("en") or ""
        show = sorted({j for n, k in enumerate(keys) if k in want for j in range(max(0, n - 2), min(len(keys), n + 3))})
        if show:
            text.append(f"## {path.relative_to(SCRIPT).as_posix()}")
        for j, n in enumerate(show):
            if j and n != show[j - 1] + 1:
                text.append("   ...")
            e, k = entries[n], keys[n]
            label = e.get("notes") or f"{GROUP[e['id']]} {limit_label(e)}"
            who = f"{SPEAKERS.get(e['speaker'], e['speaker'])} | {label}"
            text.append(f"{'>>' if k in want else '  '} {k} | {who} | {e['jp'].replace('{br}', ' / ')}")
            text.append(f"   {english[k]}")
            if k in want and k in opened:
                text.append(f"   [open finding: {opened[k]}]")
            if lang2:
                text.append(f"   [{lang2}] {e.get(lang2, '')}")
    text.append(f"## END - {len(want)} entries")  # reviewers stop after one Read pass; this tells them they did
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    # the English each reviewed line had, so `fix --since` won't put a fix over a line edited after the review
    shown = {k: english.get(k, "") for k in want}
    (out.parent / f"{out.name}.hashes").write_text("".join(f"{k}\t{digest(v)}\n" for k, v in sorted(shown.items())),
                                                   encoding="utf-8", newline="\n")
    print(f"{len(want)} entries to {out}")
    return 0


def chapters(synopsis, out):
    """One file per chapter for the story pass, `>> id | speaker | JP` / EN in story order (story() maps them)."""
    out.mkdir(parents=True, exist_ok=True)
    placed, written = set(), set()
    for n, (name, entries) in enumerate(story(synopsis), 1):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "chapter"
        path = out / f"{n:02d}_{slug}.txt"
        rows = [f">> {entry_key(e)} | {SPEAKERS.get(e['speaker'], e['speaker'])} | {e.get('notes') or ''} | "
                f"{e['jp'].replace('{br}', ' / ')}\n   {e.get('en', '')}\n" for e in entries if e.get("jp")]
        path.write_text("".join(rows) + f"## END - {len(rows)} entries\n", encoding="utf-8", newline="\n")
        placed |= {entry_key(e) for e in entries}
        written.add(path.name)
    lost = [k for k, e in index().items() if e.get("jp") and k not in placed]
    stray = sorted(p.name for p in out.glob("*.txt") if p.name not in written)
    print(f"{len(written)} chapters in {out}")
    if stray:
        print(f"warning: old chapter files not written this run: {stray[:8]}")
    if lost:
        print(f"{len(lost)} entries in no chapter (add `scripts:` globs to {synopsis}): {lost[:8]}")
    return 1 if lost or not written else 0


def fit(text, box=None, key=None):
    """Dry run for translators: width per line against the limit of an entry in that box; with key, that entry's
    own limit and every check problems() runs (codes, glossary, stub against its JP), as check would see it."""
    entry = index().get(key) if key else {}
    if entry is None:
        sys.exit(f"no entry {key!r}" if key else f"no entry has box {box!r}")
    group = GROUP[entry["id"]] if key else box or "dialogue"
    for line in lines(text, group):
        print(f"{layout.cells(line):5}  {line}")
    bad = problems(entry, text, glossary()) if key else layout.problems(text.replace(NEWLINE, "\n"), group)
    print(f"limit {layout.LIMITS[group]}: " + ("; ".join(bad) or "OK"))
    return 1 if bad else 0


def terms():
    """Katakana runs, 『』/「」 names and 弱/中/強, 小/中/大 families in 2+ batches that glossary.md lacks."""
    known = {j for jps, _, _ in glossary() for j in jps}
    seen, tiers = {}, {}
    for p in existing():
        jp = "\n".join(r[-1] for r in read_tsv(p))
        found = {t.strip("・") for t in re.findall(r"[ァ-ヺ][ァ-ヺー・]{2,}", jp)}
        found |= {a or b for a, b in re.findall(r"『([^』\n]{1,12})』|「([^」。、！？…\n]{1,12})」", jp)}
        for t in found - known:
            seen.setdefault(t, set()).add(p.stem)
        for stem, tier in re.findall(r"([ァ-ヺー]{2,}|[一-鿿]{2,})([弱中強小大])", jp):
            tiers.setdefault(stem, {}).setdefault(tier, set()).add(p.stem)
    for stem, by in tiers.items():
        for family in ("弱中強", "小中大"):
            got = [t for t in family if t in by]
            if len(got) > 1 and not any(stem in j for j in known):
                seen[f"{stem}{'/'.join(got)}"] = set().union(*(by[t] for t in got))
    rows = sorted(((len(b), t, sorted(b)) for t, b in seen.items() if len(b) > 1), key=lambda r: (-r[0], r[1]))
    for n, t, b in rows:
        print(f"{t}\t{n} batches\t{' '.join(b[:6])}")
    print(f"{len(rows)} terms in 2+ batches missing from {GLOSSARY.name}")
    return 0


def opt(args, flag, default=None):
    """The value after flag; both leave args."""
    if flag not in args:
        return default
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    if "-h" in argv or "--help" in argv:  # also `batches.py split --help`: never run a subcommand by accident
        print(__doc__)
        return 0
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], list(argv[1:])
    if cmd == "split":
        return split(int(args[args.index("--size") + 1]) if "--size" in args else 3500)
    if cmd == "terms":
        return terms()
    if cmd == "coverage":
        left, opened = unreviewed()
        print("\n".join([*left, *(f"{i}: open finding: {text}" for i, text in opened.items())]))
        print(f"{len(left)} lines unreviewed, {len(opened)} with an open Critical or Important finding")
        return bool(left or opened)
    if cmd == "fit":
        box, key = opt(args, "--box"), opt(args, "--id")
        return fit(" ".join(args), box, key)
    if cmd == "chapters":
        return chapters(ROOT / opt(args, "--synopsis", "docs/synopsis.md"), ROOT / opt(args, "--out", "work/qa/story/chapters"))
    if cmd == "pairs":
        out, lang2 = opt(args, "--out"), opt(args, "--lang2")
        if not out or not args:
            sys.exit(__doc__)
        return pairs(args, ROOT / out, lang2)
    if cmd == "fix":  # a reviewer's corrections across batches: merge takes only whole batches
        dry, since = "--dry" in args, opt(args, "--since")
        names = [a for a in args if a != "--dry"]
        if len(names) != 1:
            sys.exit(__doc__)
        rows = [(r[0], "\t".join(r[1:])) for r in read_tsv(ROOT / names[0])]
        since = since or reviewed(names[0])
        if since and since != "none":
            old, rows = stale(rows, since)
            if old:
                print(f"{len(old)} rows skipped, English changed since {since} was reviewed (review them again; "
                      "--since none writes them anyway):")
                print("\n".join(f"  {i}" for i, _ in old))
        entries, terms_ = index(), glossary()
        bad = [f"{i}: {p}: {en!r}" for i, en in rows
               for p in (problems(entries[i], en, terms_) if i in entries else ["unknown id"])]
        print(f"{names[0]}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if not bad and not dry:
            merge(dict(rows), True)
        return 1 if bad else 0
    overwrite = "--overwrite" in args
    over = opt(args, "--overflow-out")
    names = [a for a in args if a != "--overwrite"]
    entries, terms_ = index(), glossary()
    if over:
        overflow(ROOT / over, [r for b in names for r in read_out(b)] if names else
                 [(i, e.get("en", "")) for i, e in entries.items()], entries)
    if cmd == "lint" or cmd == "check" and not names:
        return check_all(entries, terms_, cmd == "lint")
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed = 0
    for batch in names:
        bad, rows = check_batch(batch, entries, terms_)
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if cmd == "merge" and not bad:
            merge(rows, overwrite)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
