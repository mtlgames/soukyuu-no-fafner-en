"""The build must refuse a wrong or missing dump."""
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_rom  # noqa: E402


def listing(tmp_path, monkeypatch, sha1, name="game.iso"):
    monkeypatch.setattr(check_rom, "ROOT", tmp_path)
    (tmp_path / "game.iso").write_bytes(b"dump")
    f = tmp_path / "rom.sha1"
    f.write_text(f"# comment\n{sha1}  {name}\n", encoding="utf-8")
    return f


def test_accepts_listed_dump(tmp_path, monkeypatch):
    check_rom.check(listing(tmp_path, monkeypatch, hashlib.sha1(b"dump").hexdigest()))


def test_refuses_other_dump(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="Wrong revision"):
        check_rom.check(listing(tmp_path, monkeypatch, "0" * 40))


def test_refuses_missing_dump(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="missing"):
        check_rom.check(listing(tmp_path, monkeypatch, "0" * 40, "other.iso"))
