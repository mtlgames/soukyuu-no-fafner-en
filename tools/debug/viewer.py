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
import json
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
TEXT_OPS = (0x0E, 0x0F, 0x11)
OP_WAIT_KEY = 0x0046


def scan_loaded_fes_offsets(run, stage):
    """Map original IDs to the live u16 operands. Plain ASCII words are valid lines."""
    buf = warp.r32(run, ADDR_FES_BUF)
    pool = struct.unpack("<H", run.ws.mem(buf + 18, 2))[0]
    code = run.ws.mem(buf, pool)
    rows = json.loads((ROOT / f"script/stage{stage:02}.json").read_text("utf-8"))
    out = {}
    for row in rows:
        pos, = row["ptr"]
        op, arg = struct.unpack_from("<HH", code, pos - 2)
        if op not in TEXT_OPS:
            raise ValueError(f"wrong FES at {row['id']}")
        out[int(row["id"].split("_")[1], 16)] = arg
    return out


def view_strings(
    rom: Path,
    out_dir: Path,
    stage: int = 1,
    ids: list[int] | None = None,
    offsets: list[int] | None = None,
    make_sheet: bool = False,
    timeout: int = 300,
    style: int = 0x11,
    portrait: int | None = None,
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

        catalog = scan_loaded_fes_offsets(run, stage)
        originals = list(catalog)
        if offsets is not None:
            targets = [(i, off) for i, off in enumerate(offsets)]
        else:
            if ids is None:
                ids = list(range(min(10, len(catalog))))
            targets = []
            for idx in ids:
                if not 0 <= idx < len(catalog):
                    raise IndexError(f"stage {stage}: string id {idx} out of range (0..{len(catalog)-1})")
                targets.append((idx, originals[idx]))

        # Let the first dialogue call finish and settle onto OP_WAIT_KEY (0x0046)
        run.ws.call("memory.write", address=fes_pc_after, base64=base64.b64encode(struct.pack("<H", OP_WAIT_KEY)).decode())
        run.base = run.ws.call("cpu.status")["us"]
        f = 8
        run.run_to(f)

        for n, (idx, off) in enumerate(targets):
            # Optional stage 1 actor setup as in the battle script (op 17). It stays up for the lines after it.
            load = portrait is not None and not n
            loop_code = struct.pack("<HHH", style, catalog[off], OP_WAIT_KEY)
            if load:
                loop_code = struct.pack("<6H", 23, 51, 65535, portrait, 0, 31) + loop_code
            run.ws.call("memory.write", address=fes_op_pc, base64=base64.b64encode(loop_code).decode())
            warp.w32(run, ADDR_FES_PC, fes_op_pc)

            # Allow the FES VM to settle at WAIT_KEY after any portrait load.
            f += 30 if load else 3
            run.run_to(f)
            # Instant typewriter completion so every glyph renders
            warp.w32(run, warp.ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
            f += 5
            run.run_to(f)

            shot_name = f"s{stage:02d}_{idx:04d}_{off:04x}.png"
            shot_path = Path(run.shot(shot_name))
            for _ in range(30):  # the box can hang ~80 frames (stages 10, 11): same picture, so wait (a repeat stays)
                if not shots or text_area(shot_path, style) != text_area(shots[-1], style):
                    break
                f += 5
                run.run_to(f)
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


def text_area(png_path: Path, style: int) -> bytes:
    """The picture without what moves by itself: the cursor (x=444 up), and the face above a dialogue box."""
    w, h, bpp, rows = sheetmod.read_png(str(png_path))
    return b"".join(row[:440 * bpp] for row in rows[200 if style == 0x11 else 0:])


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
    ap.add_argument("--style", type=lambda v: int(v, 0), choices=TEXT_OPS, default=17)
    ap.add_argument("--portrait", type=int, choices=(0, 1, 8, 9, 12, 13), help="portrait layout")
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

    shots = view_strings(rom, out, stage=a.stage, ids=ids, offsets=offsets,
                         make_sheet=a.sheet, style=a.style, portrait=a.portrait)
    print(f"viewed {len(shots)} strings -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
