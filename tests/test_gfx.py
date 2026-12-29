"""The texture gate must notice a missing, extra or outdated redraw (it once passed on an empty folder)."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
pytest.importorskip("PIL")
import gfx  # noqa: E402

pytestmark = pytest.mark.skipif(not gfx.extract.ISO.exists(), reason="needs the dump")
NAME = "data/menu/title/ti_men0.gim"


def test_gate(tmp_path, monkeypatch):
    drawn = list(gfx.draw())
    monkeypatch.setattr(gfx, "draw", lambda: drawn)
    assert gfx.check() == []

    shutil.copytree(gfx.OUT, tmp_path / "out")
    monkeypatch.setattr(gfx, "OUT", tmp_path / "out")
    png = gfx.OUT / f"{NAME}.png"
    shutil.copy(gfx.OUT / "data/menu/title/ti_men1.gim.png", png)
    assert any(NAME in line and ("stale" in line or "original is" in line) for line in gfx.check())
    png.unlink()
    assert gfx.check() == [f"{NAME}: no redraw in gfx/out/"]

    shutil.rmtree(gfx.OUT)
    rows = list(gfx.survey().values()).count("redraw")
    assert len(gfx.check()) == rows == 60
