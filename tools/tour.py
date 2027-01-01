"""Phase 8 screen tour, from cold boots: every scene of tools/debug/*.tsv, every script line in its own box, and every
story event as the player sees it (one line in five).

    python -X utf8 tools/tour.py --rom build/fafner_en.iso --out work/qa/tour [--only scene/title,s01_dialogue] [--jobs 4]
    python -X utf8 tools/tour.py --rom "rom/Soukyuu no Fafner.iso" --out work/qa/tour_jp     (the reference, same ids)

Writes OUT/sheets/<job>/NN.png for the reviewers and OUT/cover/<job>/log.txt, the strings each job drew, for textcover.py
(ids in OUT/cover/strings.tsv) and for `qa_gate.py scope`, which lists the jobs a text edit touches (the "/" of a job
name is "_" in both). Lines are shown by the viewer; menu text is logged from the game's draw routine.
A job that already ran on the same disc and the same scene row is skipped.
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/debug"))
import viewer  # noqa: E402  (puts the skill's scripts on the path)
import warp  # noqa: E402
import emu  # noqa: E402
import psp  # noqa: E402
import english  # noqa: E402
import extract  # noqa: E402
import fescode  # noqa: E402

TABLES = ("scenes", "boxes", "tour", "firmware")
DRAW_TEXT = 0x0882624C  # a0: the string, NUL-terminated
DRAWN = re.compile(rb"DRAW<(.*?)>END", re.S)
CROPS = {"dialogue": (0, 200, 480, 272), "battle_text": (0, 200, 480, 272), "radio": (0, 0, 480, 92),
         "tutorial": (0, 86, 480, 178)}
STYLES = {"dialogue": 0x11, "battle_text": 0x0F, "radio": 0x0F, "tutorial": 0x0E}
DRAWS = threading.local()  # .on in threads whose emulator logs the strings it draws


class DrawLog(emu.CappedLog):
    """Keeps only the drawn strings of the emulator's log, which grows by 50 KB a frame."""

    def run(self):
        seen, rest = {}, b""
        with self.file as out, self.stream as src:
            while chunk := src.read1(1 << 16):
                rest += chunk.replace(b"\r", b"")
                for m in DRAWN.finditer(rest):
                    seen[m[1].decode("cp932", "replace")] = None
                rest = rest[-4096:]
            out.write(json.dumps(list(seen), ensure_ascii=False).encode())


class LoggedRun(psp.Run):
    def __init__(self, emulator, iso, out, state=None, memstick=None, extra=()):
        on = getattr(DRAWS, "on", False)
        super().__init__(emulator, iso, out, state, memstick, ["--log", *extra] if on else extra)
        if on:
            self.ws.call("cpu.breakpoint.add", address=DRAW_TEXT, enabled=False, log=True, logFormat="DRAW<{a0:s}>END")


def string_ids():
    """{string id: number for textcover.py}: the bank above the original offset."""
    out = {}
    for n, (bank, _) in enumerate(extract.sources()):
        for row in english.rows(bank):
            out[row["id"]] = (n << 24) + row["offset"]
    return out


def menu_patterns():
    """[(id, regex of the line as drawn)] of the executable's strings, both as stored and after printf."""
    texts, out = english.values("eboot"), []
    for row in english.rows("eboot"):
        text = re.escape(texts[row["offset"]].lstrip("!#"))
        out.append((row["id"], re.compile("[!#]?" + re.sub(r"%-?\d*[sdcx]", "(.*)", text) + r"\s*", re.S)))
    return out


def drawn_ids(lines, patterns):
    """Ids of the strings in the drawn `lines`, and of those a format string put into them ("%s: %s")."""
    lines, found = list(lines), {}
    for line in lines:  # grows by each format's parts, which are always shorter
        for key, pattern in patterns:
            if match := pattern.fullmatch(line):
                found[key] = None
                lines += [part for part in match.groups() if part and part != line and part not in lines]
    return list(found)


def line_jobs():
    """{job: (stage, box, portrait layout, [(index, id)])}, without repeats of the same line in the same box."""
    jobs, seen = {}, {}
    for bank, src in extract.sources():
        if not bank.startswith("stage"):
            continue
        layouts = {pos: layout for pos, layout, _ in fescode.battle_lines(src)}
        for n, row in enumerate(english.rows(bank)):
            layout = layouts.get(row["ptr"][0])
            twin = row["jp"], row["en"], row["box"], layout
            first = seen.setdefault(twin, row["id"])
            name = f"s{bank[5:]}_{row['box']}" + ("" if layout is None else f"_{layout}")
            job = jobs.setdefault(name, (int(bank[5:]), row["box"], layout, [], []))
            job[4].append(row["id"])
            if first == row["id"]:
                job[3].append(n)
    return jobs


def run_lines(rom, out, name, job):
    stage, box, layout, ids, shown = job
    work = out / "_run" / name
    shots = viewer.view_strings(rom, work, stage=stage, ids=ids, style=STYLES[box], portrait=layout) if ids else []
    contact_sheets(shots, CROPS[box], 2, 12, out / "sheets" / name)
    shutil.rmtree(work, ignore_errors=True)
    return shown


def contact_sheets(shots, crop, cols, rows, folder):
    """Pages of `shots` as folder/00.png.., replacing the last run's."""
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.png"):
        old.unlink()
    x0, y0, x1, y1 = crop
    w, h = x1 - x0 + 4, y1 - y0 + 4
    for page in range(0, len(shots), cols * rows):
        part = shots[page:page + cols * rows]
        sheet = Image.new("RGB", (cols * w, (len(part) + cols - 1) // cols * h), (70, 0, 70))
        for i, shot in enumerate(part):
            with Image.open(shot) as im:
                sheet.paste(im.convert("RGB").crop(crop), (i % cols * w, i // cols * h))
        sheet.save(folder / f"{page // (cols * rows):02}.png")


def story_jobs():
    """{job: (stage, [(event, code position, lines)])} of the events with full-screen dialogue."""
    jobs = {}
    for bank, src in extract.sources():
        if not bank.startswith("stage"):
            continue
        names, event, lines = fescode.labels(src), None, Counter()
        for pos, op in fescode.ops(src):
            if pos in names:
                event = pos
            lines[event] += op == STYLES["dialogue"]
        jobs[f"story/{bank}"] = int(bank[5:]), [(names[pos], pos, n) for pos, n in lines.items() if n]
    return jobs


def run_story(rom, out, name, job):
    """From a running prologue jump to each event and read on: a shot of its first line and of every fifth."""
    stage, events = job
    work = out / "_run" / name.replace("/", "_")
    shutil.rmtree(work, ignore_errors=True)
    shots, run = [], None

    def finish_line():
        run.base = run.ws.call("cpu.status")["us"]
        run.run_to(12)
        warp.w32(run, warp.ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
        run.run_to(18)

    def next_line():
        """Press circle until the next line starts: chapter cards and movies between lines take it too."""
        for _ in range(12):
            if warp.wait_bp(run, warp.PC_FES_SHOWTEXT, 150):
                return True
            run.base = run.ws.call("cpu.status")["us"]
            run.press({"circle"})
            run.run_to(6)
            run.press(set())
        return False

    try:
        for event, pos, count in events:
            if run is None:
                run = psp.Run(psp.find_emu(None), str(rom), str(work))
                run.ws.s.settimeout(240)
                warp.enter_run_stage(run, stage=stage, phase=0)
                if not warp.wait_bp(run, warp.PC_FES_SHOWTEXT, 3600):
                    raise RuntimeError("no dialogue")
                finish_line()
            warp.w32(run, viewer.ADDR_FES_PC, warp.r32(run, viewer.ADDR_FES_BUF) + pos)
            for line in range(count):
                if line:
                    run.press({"circle"})
                    run.run_to(22)
                    run.press(set())
                if not next_line():
                    if not line:
                        raise RuntimeError(f"{event} showed no line")
                    run.close()  # a branch skipped the rest and the event ended: start again for the next one
                    run = None
                    break
                finish_line()
                if line % 5 == 0:
                    shots.append(run.shot(f"{event}_{line:03}.png"))
    finally:
        if run:
            run.close()
    contact_sheets(shots, (0, 0, 480, 272), 2, 4, out / "sheets" / name.replace("/", "_"))
    shutil.rmtree(work, ignore_errors=True)
    return []


def run_scene(rom, out, row, patterns):
    work = out / "_run" / row["scene"]
    DRAWS.on = True
    try:
        ok, why = warp.run_scene(rom, row, work)
    finally:
        DRAWS.on = False
    if not ok:
        raise RuntimeError(why)
    sheets = out / "sheets" / f"scene_{row['scene']}"
    pages = sorted(work.glob("k*.png"))
    contact_sheets(pages, (0, 0, 480, 272), 2, 4, sheets)
    if not pages:
        shutil.copy(work / "final.png", sheets / "00.png")
    lines = json.loads((work / "ppsspp.log").read_text("utf-8"))
    cover = out / "cover" / f"scene_{row['scene']}"
    cover.mkdir(parents=True, exist_ok=True)
    (cover / "drawn.json").write_text(json.dumps(lines, ensure_ascii=False, indent=0), "utf-8")
    return drawn_ids(lines, patterns)


def retitled(sfo, folder, title):
    """A save's PARAM.SFO moved to another folder name, with another title."""
    out = bytearray(sfo)
    keys, values, count = struct.unpack_from("<III", sfo, 8)
    for i in range(count):
        name, _, _, room, at = struct.unpack_from("<HHIII", sfo, 20 + 16 * i)
        name = sfo[keys + name:sfo.index(0, keys + name)]
        if new := {b"SAVEDATA_DIRECTORY": folder, b"SAVEDATA_TITLE": title}.get(name):
            new = new.encode() + b"\0"
            struct.pack_into("<I", out, 20 + 16 * i + 4, len(new))
            out[values + at:values + at + room] = new.ljust(room, b"\0")
    return bytes(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", help="comma-separated job names, or a prefix ending in *")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    rom, out = args.rom.resolve(), args.out.resolve()
    emu.CappedLog, psp.Run = DrawLog, LoggedRun
    with rom.open("rb") as disc:
        disc_key = hashlib.file_digest(disc, "sha1").hexdigest()
    numbers, patterns = string_ids(), menu_patterns()
    (out / "cover").mkdir(parents=True, exist_ok=True)
    (out / "cover/strings.tsv").write_text("".join(f"{k}\t{v:08x}\n" for k, v in numbers.items()), "utf-8")
    texts = [(row["id"], row["en"].replace("\n", " ")) for bank, _ in extract.sources() for row in english.rows(bank)]
    (out / "cover/text.tsv").write_text("id\ten\n" + "".join(f"{k}\t{en}\n" for k, en in texts), "utf-8")

    jobs = {name: (repr(job[:4]), lambda n=name, j=job: run_lines(rom, out, n, j)) for name, job in line_jobs().items()}
    for name, job in story_jobs().items():
        jobs[name] = repr(job), lambda n=name, j=job: run_story(rom, out, n, j)
    rows = {}
    for table in TABLES:
        for row in warp.read_scenes(ROOT / f"tools/debug/{table}.tsv"):
            rows[row["scene"]] = row
    del rows["continue_load"]  # shows a save the Japanese version wrote; load_marker loads this build's own
    for name, row in rows.items():
        jobs[f"scene/{name}"] = row["raw"], lambda r=row: run_scene(rom, out, r, patterns)

    def load_own_save():
        """Load screen with every slot full: the game's own save, and copies of it under its longest titles."""
        run_scene(rom, out, {**rows["firmware"], "scene": "load_save"}, patterns)
        saves = out / "_run/load_save/memstick/PSP/SAVEDATA"
        titles = [v for v in english.values("eboot").values() if v.endswith(("Title)", "Interval)", "Briefing)"))]
        for slot, title in enumerate(sorted(titles, key=len)[-13:], 2):
            copy = saves / f"ULJS{6000 + slot:08}"
            shutil.copytree(saves / "ULJS00006001", copy)
            sfo = (copy / "PARAM.SFO").read_bytes()
            (copy / "PARAM.SFO").write_bytes(retitled(sfo, copy.name, title))
        row = rows["load_marker"]
        keys = row["params"]["keys"] + ",wait60,shot" + ",down,wait20,shot" * 13
        return run_scene(rom, out, {**row, "params": {"sav": str(saves), "keys": keys}}, patterns)

    jobs["scene/load_marker"] = rows["load_marker"]["raw"] + "own saves", load_own_save
    if args.only:
        names = args.only.split(",")
        jobs = {k: v for k, v in jobs.items() if any(k == n or n[-1] == "*" and k.startswith(n[:-1]) for n in names)}

    def do(name):
        key, work = jobs[name]
        folder = out / "cover" / name.replace("/", "_")
        stamp = folder / "key.txt"
        key = f"{disc_key} {key}"
        cached = stamp.exists() and stamp.read_text("utf-8") == key
        if not cached:
            shown = work()
        elif name.startswith("scene/"):
            shown = drawn_ids(json.loads((folder / "drawn.json").read_text("utf-8")), patterns)
        else:
            return "cached"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "log.txt").write_text("".join(f"TEXT {numbers[k]:08x}\n" for k in shown), "utf-8")
        stamp.write_text(key, "utf-8")
        return f"{len(shown)} strings" + " (cached)" * cached

    failed = []
    with ThreadPoolExecutor(args.jobs) as pool:
        runs = {pool.submit(do, name): name for name in jobs}
        for n, run in enumerate(as_completed(runs), 1):
            try:
                result = run.result()
            except Exception as e:  # one bad scene must not stop the tour: it is listed and fails the run
                result = f"FAILED {e}"
                failed.append(runs[run])
            print(f"[{n}/{len(runs)}] {runs[run]}: {result}", flush=True)
    print(f"{len(runs) - len(failed)}/{len(runs)} ok", *failed)
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
