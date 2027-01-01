"""Independent text reviews by the review agent, four at a time, with everything it needs inlined in the prompt.

    python -X utf8 tools/review.py batch NAME=b001,b002 ...   accuracy: work/review/NAME.txt (pairs) and NAME.md (report)
    python -X utf8 tools/review.py batch menus=eboot,param    a whole script bank, with each line's box
    python -X utf8 tools/review.py batch NAME=todo            the lines `batches.py coverage` lists
    python -X utf8 tools/review.py story [CHAPTER ...]        story pass: by default every chapter without a verdict for
                                                              its present text; records the reviewer's own assessment

A chapter that changes after its review needs another one: never write a verdict for text the reviewer didn't see.
"""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
STORY = "work/qa/story"
AGENT = "antigravity:gemini-4-neon-high"  # the harness's setting, over docs/decisions.md D8


def python(*args, **kw):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", **kw)


def read(path):
    return (ROOT / path).read_text("utf-8")


def ask(brief, source, report):
    shared = ["glossary.md", "docs/style-reference.md", "docs/synopsis.md", "docs/boxes.tsv"]
    prompt = "\n\n".join([read(brief), "Everything you need is below; run no commands and open no files.",
                          *(f"===== {p} =====\n{read(p)}" for p in shared), f"===== FILE TO REVIEW =====\n{read(source)}"])
    start = time.time()
    r = python(f"{SCRIPTS}/review_agent.py", AGENT, "--out", report, input=prompt)
    print(f"{report}: exit {r.returncode}, {time.time() - start:.0f} s {r.stderr[-300:] if r.returncode else ''}", flush=True)
    return r.returncode


def batch(job):
    name, batches = job.split("=")
    report = ROOT / f"work/review/{name}.md"
    if report.exists():  # its findings count until a later report clears them
        print(f"{report} exists: pick a new name")
        return 1
    r = python("tools/batches.py", "pairs", *batches.split(","), "--out", f"work/review/{name}.txt")
    if r.returncode:
        print(r.stdout + r.stderr)
        return 1
    if ask("docs/reviewer-brief.md", f"work/review/{name}.txt", report.relative_to(ROOT).as_posix()):
        report.unlink(missing_ok=True)
        return 1
    with report.open("a", encoding="utf-8", newline="\n") as f:  # orders the reports: batches.reviews
        f.write(f"\n\nReviewed at {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
    return 0


def story(chapter):
    report = f"{STORY}/reports/{chapter}.md"
    (ROOT / report).parent.mkdir(parents=True, exist_ok=True)
    if ask("docs/story-reviewer-brief.md", f"{STORY}/chapters/{chapter}.txt", report):
        return 1
    r = python(f"{SCRIPTS}/qa_gate.py", "verdict", report, f"{STORY}/verdicts/{chapter}.tsv")
    print(r.stdout.strip() + r.stderr.strip(), flush=True)
    return r.returncode


def due():
    """Chapters whose present text has no verdict."""
    for args in (["tools/batches.py", "chapters"],
                 [f"{SCRIPTS}/qa_gate.py", "init", f"{STORY}/manifest.tsv", f"{STORY}/chapters", "--glob", "*.txt"]):
        r = python(*args)
        if r.returncode:
            sys.exit(r.stdout + r.stderr)
    r = python(f"{SCRIPTS}/qa_gate.py", "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts")
    names = [p.stem for p in sorted((ROOT / STORY / "chapters").glob("*.txt"))]
    return [n for n in names if n in r.stdout + r.stderr]


def main(args):
    if not args or args[0] not in ("batch", "story") or args == ["batch"]:
        sys.exit(__doc__)
    kind, jobs = args[0], args[1:]
    if kind == "story":
        waiting = due()
        jobs = jobs or waiting
        print("to review:", *jobs)
    with ThreadPoolExecutor(4) as pool:
        return any(list(pool.map(batch if kind == "batch" else story, jobs)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
