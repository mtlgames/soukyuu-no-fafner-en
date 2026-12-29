"""FES string viewer for Soukyuu no Fafner: Dead Aggressor (ULJS-00006).

Boots a stage cold into its real dialogue box and displays any list of FES string IDs
(or pool offsets) through the game's own FES VM (`op 0x11` -> `show_dialogue_text`
`0x0885a318` -> `draw_dialogue_box` `0x0885a430`) in a single cold boot, with no button
presses or mid-loop breakpoints.

Logs `TEXT s<stage:02d>_<off:04x>` to `<out>/log.txt` for `textcover.py`.

    python -X utf8 tools/debug/viewer.py --rom build/fafner_en.iso --out work/qa/viewer --stage 1 --ids 0,10,50,100
    python -X utf8 tools/debug/viewer.py --rom build/fafner_en.iso --out work/qa/viewer --stage 1 --range 0:20 --sheet
    python -X utf8 tools/debug/viewer.py --rom build/fafner_en.iso --out work/qa/viewer --verify
"""
import argparse
import base64
import re
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import skill  # noqa: E402
if skill.SCRIPTS not in sys.path:
    sys.path.append(skill.SCRIPTS)
import psp  # noqa: E402
import sheet as sheetmod  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import warp  # noqa: E402

ADDR_FES_BUF = 0x0896F2C0
ADDR_FES_PC = 0x0896F2D4
ADDR_FES_POOL = 0x0896F2D8
TEXT_OPS = (0x0E, 0x0F, 0x11)
OP_WAIT_KEY = 0x0046

_ASSET_RE = re.compile(rb"^[A-Za-z0-9_./\\-]+$")


def is_dialogue_bytes(raw: bytes) -> bool:
    """True for Japanese Shift-JIS dialogue strings or translated/marker English dialogue strings."""
    if not raw:
        return False
    if max(raw) >= 0x80:
        return True
    # Translated/marker ASCII dialogue contains spaces or punctuation like [id] / ! / ? / .
    if _ASSET_RE.match(raw):
        return False
    return all(b in (9, 10, 13) or 32 <= b < 127 for b in raw)


def scan_loaded_fes_offsets(run) -> list[tuple[int, bytes]]:
    """Read the loaded FES buffer from PSP RAM and return unique (pool_offset, raw_bytes) in code order."""
    fes_buf = warp.r32(run, ADDR_FES_BUF)
    hdr = run.ws.mem(fes_buf, 0x18)
    code_off = struct.unpack_from("<H", hdr, 0x0E)[0]
    pool_off = struct.unpack_from("<H", hdr, 0x12)[0]
    code_bytes = run.ws.mem(fes_buf + code_off, pool_off - code_off)
    pool_base = warp.r32(run, ADDR_FES_POOL)
    pool_bytes = run.ws.mem(pool_base, 0x10000)

    seen = set()
    out = []
    for pos in range(0, len(code_bytes) - 2, 2):
        op, arg = struct.unpack_from("<HH", code_bytes, pos)
        if op in TEXT_OPS and arg not in seen and arg < len(pool_bytes):
            if arg > 0 and pool_bytes[arg - 1] != 0:
                continue  # mid-string coincidental match
            end = pool_bytes.find(b"\0", arg, min(len(pool_bytes), arg + 512))
            if end > arg:
                raw = pool_bytes[arg:end]
                if is_dialogue_bytes(raw):
                    seen.add(arg)
                    out.append((arg, raw))
    return out


def view_strings(
    rom: Path,
    out_dir: Path,
    stage: int = 1,
    ids: list[int] | None = None,
    offsets: list[int] | None = None,
    make_sheet: bool = False,
    timeout: int = 300,
) -> list[Path]:
    """Cold-boot STAGE, display every requested string ID/offset in the game's own dialogue box."""
    emu = psp.find_emu(None)
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    log_lines = []
    shots: list[Path] = []

    run = psp.Run(emu, str(rom), str(out_dir))
    try:
        run.ws.s.settimeout(timeout)
        warp.enter_run_stage(run, stage=stage, phase=0)
        if not warp.wait_bp(run, warp.PC_FES_SHOWTEXT, 3600):
            raise RuntimeError(f"stage {stage}: never reached show_dialogue_text")

        fes_pc_after = warp.r32(run, ADDR_FES_PC)
        fes_op_pc = fes_pc_after - 4

        catalog = scan_loaded_fes_offsets(run)
        if offsets is not None:
            targets = [(i, off) for i, off in enumerate(offsets)]
        else:
            if ids is None:
                ids = list(range(min(10, len(catalog))))
            targets = []
            for idx in ids:
                if not 0 <= idx < len(catalog):
                    raise IndexError(f"stage {stage}: string id {idx} out of range (0..{len(catalog)-1})")
                targets.append((idx, catalog[idx][0]))

        # Let the first dialogue call finish and settle onto OP_WAIT_KEY (0x0046)
        run.ws.call("memory.write", address=fes_pc_after, base64=base64.b64encode(struct.pack("<H", OP_WAIT_KEY)).decode())
        run.base = run.ws.call("cpu.status")["us"]
        f = 8
        run.run_to(f)

        for idx, off in targets:
            # Rewrite mini-loop [0x0011, off, 0x0046] at fes_op_pc and point FES PC at it
            loop_code = struct.pack("<HHH", 0x0011, off & 0xFFFF, OP_WAIT_KEY)
            run.ws.call("memory.write", address=fes_op_pc, base64=base64.b64encode(loop_code).decode())
            warp.w32(run, ADDR_FES_PC, fes_op_pc)

            # 3 frames for FES VM to execute 0x0011 -> show_dialogue_text -> settle at 0x0046
            f += 3
            run.run_to(f)
            # Instant typewriter completion so every glyph renders
            warp.w32(run, warp.ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
            f += 5
            run.run_to(f)

            shot_name = f"s{stage:02d}_{idx:04d}_{off:04x}.png"
            shot_path = Path(run.shot(shot_name))
            shots.append(shot_path)
            log_lines.append(f"TEXT s{stage:02d}_{off:04x}")

        (out_dir / "log.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
        if make_sheet and shots:
            import subprocess
            subprocess.run([
                sys.executable, "-X", "utf8", str(Path(skill.SCRIPTS) / "sheet.py"),
                *[str(p) for p in shots], "--out", str(out_dir / "sheet.png"), "--cols", "2", "--div", "1",
            ], check=True)
        return shots
    finally:
        run.close()


def crop_hash(png_path: Path) -> bytes:
    """Hash the lower dialogue box region (y=200..272) to verify distinct text rendered."""
    w, h, bpp, rows = sheetmod.read_png(str(png_path))
    return b"".join(rows[y] for y in range(min(200, h), h))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stage", type=int, default=1)
    ap.add_argument("--ids", help="comma-separated sequential string indices in the stage (e.g. 0,10,50)")
    ap.add_argument("--offsets", help="comma-separated hex pool offsets (e.g. 0x111c,0x1146)")
    ap.add_argument("--range", dest="id_range", help="START:END slice of sequential string indices")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--verify", action="store_true", help="prove viewer renders 4 distinct arbitrary string IDs")
    a = ap.parse_args(argv)

    rom = Path(a.rom).resolve()
    out = Path(a.out).resolve()

    if a.verify:
        test_ids = [0, 25, 120, 250]
        shots = view_strings(rom, out, stage=a.stage, ids=test_ids, make_sheet=True)
        for p in shots:
            if psp.blank(str(p)):
                print(f"FAIL: blank shot {p}")
                return 1
        hashes = [crop_hash(p) for p in shots]
        if len(set(hashes)) != len(shots):
            print(f"FAIL: duplicate dialogue box renders ({len(set(hashes))}/{len(shots)} unique)")
            return 1
        print(f"viewer verify ok: {len(shots)} distinct strings rendered in 1 cold boot -> {out / 'sheet.png'}")
        return 0

    ids = None
    offsets = None
    if a.offsets:
        offsets = [int(x, 0) for x in a.offsets.split(",") if x.strip()]
    elif a.ids:
        ids = [int(x, 0) for x in a.ids.split(",") if x.strip()]
    elif a.id_range:
        lo, hi = (int(x, 0) for x in a.id_range.split(":"))
        ids = list(range(lo, hi))

    shots = view_strings(rom, out, stage=a.stage, ids=ids, make_sheet=a.sheet)
    print(f"viewed {len(shots)} strings -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
