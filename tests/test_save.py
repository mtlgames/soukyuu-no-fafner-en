"""Unit tests for tools/debug/save.py checksum and field layout."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "debug"))
import save  # noqa: E402


def test_sys_save_roundtrip_and_checksum():
    raw = bytearray(save.SYS_SIZE)
    struct.pack_into("<IIIfffH", raw, 0, 1, 0, 0x800000, 0.7, 0.7, 0.7, 0)
    struct.pack_into("<H", raw, save.SYS_CHK_OFF, save.calc_checksum(raw, save.SYS_CHK_OFF))
    kind, ok, _, _ = save.verify_bytes(bytes(raw))
    assert kind == "sys" and ok

    edited = save.patch_sys(bytes(raw), cleared=1, stages=0x3FFF, album=0xFFFFFFFF, weapons=0xFFFF, vol_bgm=0.5)
    info = save.parse_sys(edited)
    assert info["checksum_ok"]
    assert info["game_cleared"] == 1
    assert info["cleared_stages"] == 0x3FFF
    assert info["album_mask"] == 0xFFFFFFFF
    assert info["weapons"] == 0xFFFF
    assert abs(info["vol_bgm"] - 0.5) < 1e-6


def test_game_save_roundtrip_and_checksum():
    raw = bytearray(save.GAME_SIZE)
    struct.pack_into("<H", raw, save.GAME_CHK_OFF, save.calc_checksum(raw, save.GAME_CHK_OFF))
    kind, ok, _, _ = save.verify_bytes(bytes(raw))
    assert kind == "game" and ok

    edited = save.patch_game(
        bytes(raw), stage=11, phase=2, weapons=0xFFFF, cleared_stages=0x03FF, advance=1, route_b=1, ranks=[4] * 10
    )
    info = save.parse_game(edited)
    assert info["checksum_ok"]
    assert info["stage"] == 11 and info["stage_index"] == 10
    assert info["resume_phase"] == 2
    assert info["weapons"] == 0xFFFF
    assert info["cleared_stages"] == 0x03FF
    assert info["route_flags"][0] == 1 and info["route_flags"][1] == 1
    assert info["ranks"][:10] == [4] * 10
