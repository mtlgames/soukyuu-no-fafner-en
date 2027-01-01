"""The phase 8 check, on the last tour (tools/tour.py) of build/fafner_en.iso. Exit 0 only when all of these hold:
the disc boots, the movies play to their end, every sheet has a passing verdict on this build, every string was shown or has a reason in docs/text_unshown.tsv,
and the text of centred boxes is in the middle.

    python -X utf8 tools/qa_check.py
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENES = "work/qa/tour/sheets/scene_"
# the six album captions of a sheet (pages are 484x276 apart), and the interval map's place name
ALBUM = [f"{120 + 484 * (i % 2)},{215 + 276 * (i // 2)},242,18" for i in range(6)]
WHITE = ["--ink", "255,255,255", "--diff", "70", "--tol", "3"]

CHECKS = [
    ["emu.py", "build/fafner_en.iso", "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke",
     "--timeout", "3600"],
    ["tools/movie_check.py"],
    ["qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"],
    ["textcover.py", "work/qa/tour/cover", "work/qa/tour/cover/strings.tsv", "--waive", "docs/text_unshown.tsv"],
    *(["inkbox.py", f"{SCENES}album{page}/00.png", *ALBUM, *WHITE] for page in range(1, 4)),
    ["inkbox.py", SCENES + "interval_map/00.png","184,70,114,18", *WHITE],
]


def run(args):
    script = args if args[0].startswith("tools/") else ["tools/skill.py", *args]
    return subprocess.run([sys.executable, "-X", "utf8", *script], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, CHECKS))
for args, r in zip(CHECKS, results):
    lines = (r.stdout + r.stderr).strip().splitlines()
    print("FAIL" if r.returncode else "ok  ", *args[:2])
    print(*(f"     {line}" for line in lines[-15 if r.returncode else -1:]), sep="\n")
sys.exit(any(r.returncode for r in results))
