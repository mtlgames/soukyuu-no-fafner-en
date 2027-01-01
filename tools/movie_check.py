"""Does each English movie play to its end in the game? It takes the place of the opening on a test disc; left alone, the cold boot
must get past it to the title screen. (A movie the PSP can't follow stops on a picture for good, however well ffmpeg reads it.)

    python -X utf8 tools/movie_check.py [NAME ...]     shots every 300 frames in work/qa/movie_play/NAME/
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import iso9660
import movies
from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
DISC = ROOT / "build/fafner_en.iso"
OUT = ROOT / "work/qa/movie_play"
DIR = "PSP_GAME/USRDIR/DATA/MOVIE/"


def boot(disc, out, *args):
    r = subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", str(disc), "--out", str(out), "--timeout", "3600", *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return np.asarray(Image.open(out / "final.png").convert("RGB")).astype(int)


def main():
    title = boot(DISC, OUT / "title", "--route-str", "400 -;6 start;600 -")
    with open(DISC, "rb") as f:
        where = {path.lstrip("/"): (lba, size) for path, lba, size, _ in iso9660.listing(f)}
        data = {}
        for name in sys.argv[1:] or movies.NAMES:
            lba, size = where[f"{DIR}{name}.PMF"]
            f.seek(lba * 2048)
            data[name] = f.read(size)
    bad = 0
    for name, movie in data.items():
        disc = OUT / f"{name}.iso"
        iso9660.patch(str(DISC), str(disc), {DIR + "OPENING.PMF": movie})
        seconds = len(movies.frames(name)) / movies.FPS
        last = boot(disc, OUT / name, "--frames", str(int(seconds * 60) + 1500), "--shot-every", "300")
        disc.unlink()
        ok = abs(last - title).mean() < 4
        bad += not ok
        print("ok  " if ok else "FAIL", name, "" if ok else "the title screen never came")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
