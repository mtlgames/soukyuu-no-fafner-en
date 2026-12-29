"""Save editor and fixture generator for Soukyuu no Fafner: Dead Aggressor (ULJS-00006).

Reads, inspects, edits and checksum-fixes plaintext PSP DATA.BIN files captured with
`tools/debug/ppsspp-plain-save.ini` (`EncryptSave = False`). Field layout is documented
in `tools/debug/save_layout.md`.

Commands:
    python -X utf8 tools/debug/save.py inspect PATH
    python -X utf8 tools/debug/save.py edit-sys SRC_DIR DST_DIR [--cleared 1] [--stages 0x3fff] [--album 0xffffffff] [--weapons 0xffff]
    python -X utf8 tools/debug/save.py edit-game SRC_DIR DST_DIR [--stage 5] [--phase 1] [--weapons 0xffff] [--cleared-stages 0xf] [--route-b 0] [--advance 0]
    python -X utf8 tools/debug/save.py capture-base --rom "rom/Soukyuu no Fafner.iso" --out work/saves/base
    python -X utf8 tools/debug/save.py make-cases [--base work/saves/base] [--out work/saves] [--rom ...]
"""
import argparse
import base64
import os
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INI = Path(__file__).resolve().parent / "ppsspp-plain-save.ini"

SYS_SIZE = 0x1C
SYS_CHK_OFF = 0x1A
GAME_SIZE = 0xAC
GAME_CHK_OFF = 0xA8


def calc_checksum(data: bytes, chk_off: int) -> int:
    return sum(data[:chk_off]) & 0xFFFF


def verify_bytes(data: bytes) -> tuple[str, bool, int, int]:
    if len(data) == SYS_SIZE:
        kind, off = "sys", SYS_CHK_OFF
    elif len(data) == GAME_SIZE:
        kind, off = "game", GAME_CHK_OFF
    else:
        raise ValueError(f"unexpected DATA.BIN size {len(data)} (expected {SYS_SIZE} or {GAME_SIZE})")
    stored = struct.unpack_from("<H", data, off)[0]
    calc = calc_checksum(data, off)
    return kind, stored == calc, stored, calc


def parse_sys(data: bytes) -> dict:
    if len(data) != SYS_SIZE:
        raise ValueError(f"sys save must be {SYS_SIZE} bytes, got {len(data)}")
    cleared, stages, album, v_voice, v_bgm, v_se, weapons, chk = struct.unpack_from("<IIIfffHH", data, 0)
    return {
        "kind": "sys",
        "game_cleared": cleared,
        "cleared_stages": stages,
        "album_mask": album,
        "vol_voice": v_voice,
        "vol_bgm": v_bgm,
        "vol_se": v_se,
        "weapons": weapons,
        "checksum": chk,
        "checksum_ok": chk == calc_checksum(data, SYS_CHK_OFF),
    }


def patch_sys(
    data: bytes,
    *,
    cleared: int | None = None,
    stages: int | None = None,
    album: int | None = None,
    vol_voice: float | None = None,
    vol_bgm: float | None = None,
    vol_se: float | None = None,
    weapons: int | None = None,
) -> bytes:
    if len(data) != SYS_SIZE:
        raise ValueError(f"sys save must be {SYS_SIZE} bytes, got {len(data)}")
    buf = bytearray(data)
    if cleared is not None:
        struct.pack_into("<I", buf, 0x00, cleared)
    if stages is not None:
        struct.pack_into("<I", buf, 0x04, stages)
    if album is not None:
        struct.pack_into("<I", buf, 0x08, album)
    if vol_voice is not None:
        struct.pack_into("<f", buf, 0x0C, vol_voice)
    if vol_bgm is not None:
        struct.pack_into("<f", buf, 0x10, vol_bgm)
    if vol_se is not None:
        struct.pack_into("<f", buf, 0x14, vol_se)
    if weapons is not None:
        struct.pack_into("<H", buf, 0x18, weapons & 0xFFFF)
    struct.pack_into("<H", buf, SYS_CHK_OFF, calc_checksum(buf, SYS_CHK_OFF))
    return bytes(buf)


def parse_game(data: bytes) -> dict:
    if len(data) != GAME_SIZE:
        raise ValueError(f"game save must be {GAME_SIZE} bytes, got {len(data)}")
    stage_idx = struct.unpack_from("<I", data, 0x00)[0]
    fes_vars = list(struct.unpack_from("<10I", data, 0x04))
    route_flags = list(data[0x2C:0x3C])
    ranks = list(struct.unpack_from("<14I", data, 0x3C))
    btl_state = list(struct.unpack_from("<2i", data, 0x74))
    loadout = list(struct.unpack_from("<7i", data, 0x7C))
    resume_phase = struct.unpack_from("<I", data, 0x98)[0]
    cleared_wpn_flags = struct.unpack_from("<I", data, 0x9C)[0]
    weapons = struct.unpack_from("<H", data, 0xA0)[0]
    cleared_stages = struct.unpack_from("<I", data, 0xA4)[0]
    chk = struct.unpack_from("<H", data, GAME_CHK_OFF)[0]
    return {
        "kind": "game",
        "stage_index": stage_idx,
        "stage": stage_idx + 1,
        "fes_vars": fes_vars,
        "route_flags": route_flags,
        "ranks": ranks,
        "btl_state": btl_state,
        "loadout": loadout,
        "resume_phase": resume_phase,
        "cleared_wpn_flags": cleared_wpn_flags,
        "weapons": weapons,
        "cleared_stages": cleared_stages,
        "checksum": chk,
        "checksum_ok": chk == calc_checksum(data, GAME_CHK_OFF),
    }


def patch_game(
    data: bytes,
    *,
    stage: int | None = None,
    phase: int | None = None,
    weapons: int | None = None,
    cleared_stages: int | None = None,
    advance: int | None = None,
    route_b: int | None = None,
    ranks: list[int] | None = None,
    fes_vars: list[int] | None = None,
    loadout: list[int] | None = None,
) -> bytes:
    if len(data) != GAME_SIZE:
        raise ValueError(f"game save must be {GAME_SIZE} bytes, got {len(data)}")
    buf = bytearray(data)
    if stage is not None:
        if not 1 <= stage <= 14:
            raise ValueError(f"stage must be 1..14, got {stage}")
        struct.pack_into("<I", buf, 0x00, stage - 1)
    if fes_vars is not None:
        for i, v in enumerate(fes_vars[:10]):
            struct.pack_into("<I", buf, 0x04 + i * 4, v)
    if advance is not None:
        buf[0x2C] = advance & 0xFF
    if route_b is not None:
        buf[0x2D] = route_b & 0xFF
    if ranks is not None:
        for i, r in enumerate(ranks[:14]):
            struct.pack_into("<I", buf, 0x3C + i * 4, r)
    if loadout is not None:
        for i, v in enumerate(loadout[:7]):
            struct.pack_into("<i", buf, 0x7C + i * 4, v)
    if phase is not None:
        if phase not in (0, 1, 2):
            raise ValueError(f"resume_phase must be 0, 1, or 2, got {phase}")
        struct.pack_into("<I", buf, 0x98, phase)
    if weapons is not None:
        struct.pack_into("<H", buf, 0xA0, weapons & 0xFFFF)
    if cleared_stages is not None:
        struct.pack_into("<I", buf, 0xA4, cleared_stages)
    struct.pack_into("<H", buf, GAME_CHK_OFF, calc_checksum(buf, GAME_CHK_OFF))
    return bytes(buf)


def edit_save_dir(src_dir: Path, dst_dir: Path, patch_fn, **kwargs) -> Path:
    src_dir, dst_dir = Path(src_dir), Path(dst_dir)
    if dst_dir.resolve() != src_dir.resolve():
        shutil.rmtree(dst_dir, ignore_errors=True)
        shutil.copytree(src_dir, dst_dir)
    data_path = dst_dir / "DATA.BIN"
    patched = patch_fn(data_path.read_bytes(), **kwargs)
    data_path.write_bytes(patched)
    return data_path


def capture_base(rom: Path, out_base: Path) -> None:
    """Capture game-written ULJS00006000 (sys) and ULJS00006001 (game) plaintext saves from cold boot."""
    sys.path.insert(0, str(ROOT / "tools"))
    import skill  # noqa: E402
    if skill.SCRIPTS not in sys.path:
        sys.path.append(skill.SCRIPTS)
    import psp  # noqa: E402

    def wait_bp(run, pc, max_frames=3000):
        run.ws.call("cpu.breakpoint.add", address=pc)
        target = run.ws.call("cpu.status")["us"] + round(max_frames * psp.FRAME_US)
        try:
            while True:
                st = run.ws.call("cpu.status")
                if st["stepping"]:
                    if st["pc"] == pc:
                        return True
                    if st["us"] >= target - 100:
                        return False
                    run.ws.call("cpu.runUntilTime", us=target)
                run.wait_stop(target)
        finally:
            run.ws.call("cpu.breakpoint.remove", address=pc)

    def w32(run, addr, val):
        run.ws.call("memory.write", address=addr, base64=base64.b64encode(struct.pack("<I", val)).decode())

    def tap(run, keys, f, hold=6, wait=60):
        run.run_to(f)
        run.press(keys)
        run.run_to(f + hold)
        run.press(set())
        run.run_to(f + hold + wait)
        return f + hold + wait

    emu = psp.find_emu(None)
    out_base = Path(out_base)
    tmp_root = ROOT / "work" / "qa" / "_capture_base_tmp"
    shutil.rmtree(tmp_root, ignore_errors=True)
    extra = [f"--appendconfig={INI}"]

    # 1) Capture ULJS00006001 (game save) via Briefing -> System -> Save
    d1 = tmp_root / "game"
    run = psp.Run(emu, str(rom), str(d1), extra=extra)
    try:
        assert wait_bp(run, 0x0880563C, 1800), "did not reach OP movie hook"
        run.ws.call("cpu.setReg", name="pc", value=0x08805648)
        assert wait_bp(run, 0x08805414, 600), "did not reach main_loop"
        run.ws.call("cpu.setReg", name="pc", value=0x08805474)
        assert wait_bp(run, 0x0880542C, 600), "did not reach run_stage"
        w32(run, 0x088CA000, 0)
        w32(run, 0x088CA094, 1)
        run.ws.call("memory.write", address=0x088CA01C, base64=base64.b64encode(struct.pack("<H", 0x0011)).decode())
        run.base = run.ws.call("cpu.status")["us"]
        f = 240
        run.run_to(f)
        for _ in range(4):
            f = tap(run, {"down"}, f, 6, 20)
        f = tap(run, {"circle"}, f, 6, 60)
        f = tap(run, {"circle"}, f, 6, 120)
        f = tap(run, {"circle"}, f, 6, 90)
        f = tap(run, {"left"}, f, 6, 30)
        f = tap(run, {"circle"}, f, 6, 150)
        f = tap(run, {"circle"}, f, 6, 90)
    finally:
        run.close()

    # 2) Capture ULJS00006000 (system save) via clear-data save prompt
    d2 = tmp_root / "sys"
    run = psp.Run(emu, str(rom), str(d2), extra=extra)
    try:
        assert wait_bp(run, 0x0880563C, 1800), "did not reach OP movie hook"
        run.ws.call("cpu.setReg", name="pc", value=0x08805648)
        assert wait_bp(run, 0x08805414, 600), "did not reach main_loop"
        run.ws.call("cpu.setReg", name="s0", value=1)
        run.ws.call("cpu.setReg", name="pc", value=0x08805464)
        run.base = run.ws.call("cpu.status")["us"]
        f = 180
        run.run_to(f)
        f = tap(run, {"circle"}, f, 6, 120)
        f = tap(run, {"left"}, f, 6, 30)
        f = tap(run, {"circle"}, f, 6, 150)
        f = tap(run, {"circle"}, f, 6, 120)
    finally:
        run.close()

    src_sys = d2 / "memstick" / "PSP" / "SAVEDATA" / "ULJS00006000"
    src_game = d1 / "memstick" / "PSP" / "SAVEDATA" / "ULJS00006001"
    if not (src_sys / "DATA.BIN").exists() or not (src_game / "DATA.BIN").exists():
        raise RuntimeError(f"failed to capture base saves under {tmp_root}")
    out_base.mkdir(parents=True, exist_ok=True)
    for src, name in ((src_sys, "ULJS00006000"), (src_game, "ULJS00006001")):
        dst = out_base / name
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
        kind, ok, stored, calc = verify_bytes((dst / "DATA.BIN").read_bytes())
        assert ok, f"{name}: bad checksum {stored:#x} != {calc:#x}"
    print(f"captured base saves -> {out_base}")


def make_cases(base_dir: Path, out_dir: Path, rom: Path | None = None) -> list[Path]:
    """Generate the standard edited save test cases from game-written base saves."""
    base_dir, out_dir = Path(base_dir), Path(out_dir)
    if not (base_dir / "ULJS00006000" / "DATA.BIN").exists() or not (base_dir / "ULJS00006001" / "DATA.BIN").exists():
        if rom is None:
            raise FileNotFoundError(f"base saves missing in {base_dir}; pass --rom to capture them")
        capture_base(rom, base_dir)

    specs = [
        (
            "case_stage05_briefing",
            {"cleared": 1, "stages": 0x000F, "album": 0x00FFFFFF, "weapons": 0xFFFF},
            {"stage": 5, "phase": 1, "weapons": 0xFFFF, "cleared_stages": 0x000F, "ranks": [4] * 4 + [0] * 10},
        ),
        (
            "case_stage11_interval",
            {"cleared": 1, "stages": 0x03FF, "album": 0x03FFFFFF, "weapons": 0xFFFF},
            {"stage": 11, "phase": 2, "weapons": 0xFFFF, "cleared_stages": 0x03FF, "route_b": 1, "ranks": [4] * 10 + [0] * 4},
        ),
        (
            "case_stage14_route_a",
            {"cleared": 1, "stages": 0x3FFF, "album": 0xFFFFFFFF, "weapons": 0xFFFF},
            {"stage": 14, "phase": 1, "weapons": 0xFFFF, "cleared_stages": 0x3FFF, "advance": 1, "route_b": 0, "ranks": [4] * 13 + [0]},
        ),
    ]
    made = []
    for name, sys_kw, game_kw in specs:
        cdir = out_dir / name
        shutil.rmtree(cdir, ignore_errors=True)
        edit_save_dir(base_dir / "ULJS00006000", cdir / "ULJS00006000", patch_sys, **sys_kw)
        edit_save_dir(base_dir / "ULJS00006001", cdir / "ULJS00006001", patch_game, **game_kw)
        made.append(cdir)
    return made


def _int(s: str) -> int:
    return int(s, 0)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect")
    p_ins.add_argument("path")

    p_sys = sub.add_parser("edit-sys")
    p_sys.add_argument("src")
    p_sys.add_argument("dst")
    p_sys.add_argument("--cleared", type=_int)
    p_sys.add_argument("--stages", type=_int)
    p_sys.add_argument("--album", type=_int)
    p_sys.add_argument("--weapons", type=_int)
    p_sys.add_argument("--vol-voice", type=float)
    p_sys.add_argument("--vol-bgm", type=float)
    p_sys.add_argument("--vol-se", type=float)

    p_game = sub.add_parser("edit-game")
    p_game.add_argument("src")
    p_game.add_argument("dst")
    p_game.add_argument("--stage", type=_int)
    p_game.add_argument("--phase", type=_int)
    p_game.add_argument("--weapons", type=_int)
    p_game.add_argument("--cleared-stages", type=_int)
    p_game.add_argument("--advance", type=_int)
    p_game.add_argument("--route-b", type=_int)

    p_cap = sub.add_parser("capture-base")
    p_cap.add_argument("--rom", default=str(ROOT / "rom" / "Soukyuu no Fafner.iso"))
    p_cap.add_argument("--out", default=str(ROOT / "work" / "saves" / "base"))

    p_cases = sub.add_parser("make-cases")
    p_cases.add_argument("--base", default=str(ROOT / "work" / "saves" / "base"))
    p_cases.add_argument("--out", default=str(ROOT / "work" / "saves"))
    p_cases.add_argument("--rom", default=str(ROOT / "rom" / "Soukyuu no Fafner.iso"))

    a = ap.parse_args(argv)
    if a.cmd == "inspect":
        p = Path(a.path)
        if p.is_dir():
            p = p / "DATA.BIN"
        raw = p.read_bytes()
        info = parse_sys(raw) if len(raw) == SYS_SIZE else parse_game(raw)
        for k, v in info.items():
            print(f"{k}: {v:#x}" if isinstance(v, int) and not isinstance(v, bool) and k in ("cleared_stages", "album_mask", "weapons", "checksum") else f"{k}: {v}")
        return 0 if info["checksum_ok"] else 1
    if a.cmd == "edit-sys":
        p = edit_save_dir(
            Path(a.src), Path(a.dst), patch_sys,
            cleared=a.cleared, stages=a.stages, album=a.album, weapons=a.weapons,
            vol_voice=a.vol_voice, vol_bgm=a.vol_bgm, vol_se=a.vol_se,
        )
        print("wrote", p, parse_sys(p.read_bytes()))
        return 0
    if a.cmd == "edit-game":
        p = edit_save_dir(
            Path(a.src), Path(a.dst), patch_game,
            stage=a.stage, phase=a.phase, weapons=a.weapons, cleared_stages=a.cleared_stages,
            advance=a.advance, route_b=a.route_b,
        )
        print("wrote", p, parse_game(p.read_bytes()))
        return 0
    if a.cmd == "capture-base":
        capture_base(Path(a.rom), Path(a.out))
        return 0
    if a.cmd == "make-cases":
        made = make_cases(Path(a.base), Path(a.out), Path(a.rom))
        for m in made:
            print("case:", m)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
