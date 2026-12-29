"""Phase 6 check: every line, texture and movie has its English, every line was reviewed as it stands and every chapter
has a current story verdict.

    python -X utf8 tools/translate_check.py
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from skill import SCRIPTS

PARTS = {
    "script": ["tools/batches.py", "lint"],
    "review coverage": ["tools/batches.py", "coverage"],
    "chapters": ["tools/batches.py", "chapters"],
    "textures": ["tools/gfx.py", "--check"],
    "movies": ["tools/movies.py", "check"],
    "story pass": [f"{SCRIPTS}/qa_gate.py", "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"],
}


def run(part):
    r = subprocess.run([sys.executable, "-X", "utf8", *PARTS[part]], capture_output=True, text=True, encoding="utf-8")
    print(f"== {part}: {'ok' if r.returncode == 0 else 'FAILED'}\n{(r.stdout + r.stderr).strip()[-1500:]}")
    return r.returncode


if __name__ == "__main__":
    first = run("chapters")  # rewrites the files whose hashes the story gate compares
    with ThreadPoolExecutor(4) as pool:
        rest = list(pool.map(run, [p for p in PARTS if p != "chapters"]))
    sys.exit(any([first, *rest]))
