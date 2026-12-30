"""The English build: script/*.json, gfx/out/ and the movies as the replacements build.repack expects."""
import json
from concurrent.futures import ProcessPoolExecutor

import extract
import gfx
import insert
import layout
import marker
import movies
import sfo

ROOT = extract.ROOT


def rows(bank):
    return json.loads((ROOT / f"script/{bank}.json").read_text("utf-8"))


def text(row, group):
    """As stored in the game: wrapped, or the Japanese where no English exists yet."""
    if not row["en"]:
        return row["jp"].replace("{br}", "\n")
    return "\n".join(layout.wrap(row["en"].replace("\\n", "\n"), group))


def replacements():
    files = {}
    for bank, data in extract.sources():
        saved = rows(bank)
        values = {r["offset"]: text(r, marker.group(r, n) if bank == "eboot" else r["box"]) for n, r in enumerate(saved)}
        if bank == "param":
            files["/PSP_GAME/PARAM.SFO"] = sfo.set_str(data, "TITLE", values[0x158])
        elif bank == "eboot":
            files["/PSP_GAME/SYSDIR/BOOT.BIN"] = insert.executable(data, values)
        else:
            files[f"data/script/{bank}.fes"] = insert.stage(data, values)
    files.update(marker.font_file())
    files.update(textures())
    files.update(movies.replacements())
    return files


def textures():
    paths = [path for path, action in gfx.survey().items() if action == "redraw"]
    old = [gfx.members()[path] for path in paths]
    with ProcessPoolExecutor(6) as pool:  # pure Python, 30 s in one process
        return dict(zip(paths, pool.map(gfx.encode, paths, old)))
