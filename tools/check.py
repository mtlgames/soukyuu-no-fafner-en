"""check.py: the repo's one-command check (the pre-commit hook runs it): the text lint, then every test in tests/,
a process per file."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(path):
    return path, subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(path)],
                                cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


lint = subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", "lint"], cwd=ROOT).returncode
with ThreadPoolExecutor(4) as pool:
    done = list(pool.map(run, sorted((ROOT / "tests").glob("test_*.py"))))
for path, r in done:
    summary = [line for line in r.stdout.splitlines() if " in " in line and ("passed" in line or "failed" in line or "error" in line)]
    print(f"{path.name}: {summary[-1] if r.returncode == 0 and summary else r.stdout + r.stderr}")
sys.exit(lint or any(r.returncode for _, r in done) or not done)
