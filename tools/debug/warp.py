"""PSP debug warp tool and savestate library generator for Soukyuu no Fafner (ULJS-00006).

Reaches any stage, menu, submenu, battle, result, game over, interval or ending from a cold boot
over PPSSPPHeadless's WebSocket debugger API (`psp.py`), proves each scene by RAM checks and a
non-blank screenshot, saves `OUT/<scene>.ppst` + `OUT/<scene>.png`, and boot-checks edited saves.

    python -X utf8 tools/debug/warp.py regen tools/debug/scenes.tsv --rom build/fafner_en.iso --out work/states --jobs 3
    python -X utf8 tools/debug/warp.py regen tools/debug/scenes.tsv --rom build/fafner_en.iso --out work/states --jobs 3 --resume --sav-cases "work/saves/case_*"
    python -X utf8 tools/debug/warp.py run <scene> --rom build/fafner_en.iso --out work/qa/warp [--god]
"""
import argparse
import base64
import glob
import os
import shutil
import struct
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import skill  # noqa: E402
if skill.SCRIPTS not in sys.path:
    sys.path.append(skill.SCRIPTS)
import psp  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import save as savemod  # noqa: E402

PLAIN_INI = Path(__file__).resolve().parent / "ppsspp-plain-save.ini"

# Key EBOOT RAM addresses (load base 0x08804000, verified via hle.module.list)
PC_BOOT_OP = 0x0880563C       # lui before jal play_movie("OPENING.PMF")
PC_MAIN_LOOP = 0x08805648     # jal main_loop (0x088053f0)
PC_MAIN_CHECK = 0x08805414    # lw $v0, resume_phase
PC_INIT_NEWGAME = 0x08805474  # jal init_new_game
PC_RUN_STAGE_CALL = 0x0880542C  # jal run_stage (0x08805098)
PC_PROMPT_SAVE = 0x0880544C   # jal prompt_save (0x08880038)
PC_CLEAR_SAVE = 0x08805464    # jal save_clear_data (0x088801f8)
PC_AFTER_FES_LOAD = 0x08805114  # right after fes_load in run_stage
PC_POST_BATTLE_ENTRY = 0x08805154  # checks battle_res==0, loads $s0, calls post_battle
PC_POST_BATTLE = 0x088051F4   # jal 0x8804f68 (RESULT_GOOD/NORMAL/BAD or ENDING_A/B)
PC_SKIP_END_A_FROM = 0x08805038  # jal play_movie("ENDING_A.PMF")
PC_SKIP_END_A_TO = 0x08805040    # right after ENDING_A.PMF -> album bit + FES "ENDING"
PC_SKIP_END_B_FROM = 0x08805064  # jal play_movie("ENDING_B.PMF")
PC_SKIP_END_B_TO = 0x0880506C    # right after ENDING_B.PMF -> album bit + FES "ENDING"
PC_BATTLE_LOOP = 0x0883A880   # 3D battle main loop (jal 0x36880 in run_stage)
PC_RESULT_SCREEN = 0x088046B8 # post-battle Result / Rank screen (jal 0x6b8)
PC_GAME_OVER = 0x08804588     # battle defeat Game Over / Retry menu (jal 0x588)
PC_TITLE_AFTER_SYSLOAD = 0x0887F9B8  # right after title state 0 sysload returns
PC_FES_ROUNDTITLE = 0x0885D224  # FES opcode 0x40 ROUNDTITLE (chapter card)
PC_FES_SHOWTEXT = 0x0885A318  # show_dialogue_text(char* str, s16 style)

ADDR_STAGE_INDEX = 0x088CA000   # u32 0..13
ADDR_FREE_PLAY = 0x088C9FFC     # u32 0/1
ADDR_BATTLE_RES = 0x088CA010    # u32 0=win, 1=lose, 2=quit, 3=retry
ADDR_CLEARED_STAGES_SYS = 0x088CA014  # u32 bitmask
ADDR_CLEARED_STAGES_CUR = 0x088CA018  # u32 bitmask
ADDR_WEAPONS = 0x088CA01C       # u16 bitmask
ADDR_WEAPONS_SYS = 0x088CA01E   # u16 bitmask
ADDR_ALBUM_MASK = 0x088C9FF8    # u32 bitmask
ADDR_STAGE_RANKS = 0x088CA048   # 14 x u32
ADDR_ROUTE_FLAGS = 0x088CA080   # 16 x u8
ADDR_GAME_CLEARED = 0x088CA090  # u32 0/1
ADDR_RESUME_PHASE = 0x088CA094  # u32 0=prologue, 1=briefing, 2=interval
ADDR_PLAYER_PTR = 0x088C9810    # ptr to player unit struct
ADDR_WINGMAN_PTR = 0x088C9814   # ptr to wingman unit struct
ADDR_BTL_WIN_FLAG = 0x088C9F40  # u32 !=0 -> instant Mission Clear
ADDR_BTL_LOSE_FLAG = 0x088C9F44  # u32 !=0 -> instant Game Over
ADDR_TITLE_FLAG = 0x09E5B108    # u32 1 on title
ADDR_FES_TEXT_PTR = 0x0896F2E8  # ptr to active dialogue text (0x0896fee4 when open)
ADDR_FES_TYPEWRITER = 0x0896FFE4  # u32 typewriter counter (0x7fffffff = full text)


def w32(run, addr: int, val: int) -> None:
    run.ws.call("memory.write", address=addr, base64=base64.b64encode(struct.pack("<I", val & 0xFFFFFFFF)).decode())


def w16(run, addr: int, val: int) -> None:
    run.ws.call("memory.write", address=addr, base64=base64.b64encode(struct.pack("<H", val & 0xFFFF)).decode())


def r32(run, addr: int) -> int:
    return struct.unpack("<I", run.ws.mem(addr, 4))[0]


def r16s(run, addr: int) -> int:
    return struct.unpack("<h", run.ws.mem(addr, 2))[0]


def wait_bp(run, pc: int, max_frames: int = 2400) -> bool:
    """Run until execution reaches PC (breakpoint), or return False after max_frames."""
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


def tap(run, keys: set[str], f: int, hold: int = 6, wait: int = 35) -> int:
    run.run_to(f)
    run.press(keys)
    run.run_to(f + hold)
    run.press(set())
    run.run_to(f + hold + wait)
    return f + hold + wait


def play_key_seq(run, seq: str, f: int) -> int:
    if not seq:
        return f
    for tok in seq.split(","):
        tok = tok.strip().lower()
        if not tok:
            continue
        if tok.startswith("wait"):
            n = int(tok[4:])
            f += n
            run.run_to(f)
        elif tok == "shot":  # a page of tools/tour.py's sheet
            run.shot(f"k{f:06}.png")
        else:
            keys = set(tok.split("+"))
            f = tap(run, keys, f, hold=6, wait=30)
    return f


def pin_god_hp(run) -> None:
    """Pin player (and wingman if present) current HP to max HP."""
    for ptr_addr in (ADDR_PLAYER_PTR, ADDR_WINGMAN_PTR):
        unit = r32(run, ptr_addr)
        if 0x08800000 <= unit < 0x0A000000:
            slot = r16s(run, unit + 0x1D6)
            if 0 <= slot < 8:
                max_hp = r32(run, unit + 0x1F0 + slot * 0x20)
                if 0 < max_hp < 1_000_000:
                    w32(run, unit + 0x1EC + slot * 0x20, max_hp)


def battle_notice(run, which: str) -> None:
    """Draw the HUD's "%s destroyed" (which=destroyed), "Dumping %s" (dump1) or "Dumping %s, %s" (dump2) with the
    weapon in hand. Right after a weapon switch the HUD asks each frame which weapons that drops: answer for it."""
    run.press({"triangle"})
    for _ in range(12):  # the picture is some frames behind
        if not wait_bp(run, 0x0883DE7C, 120):  # the answer is at sp+0x40 and sp+0x44
            raise RuntimeError("the weapon switch never asked for dropped weapons")
        run.press(set())
        sp, s2 = (run.ws.call("cpu.getReg", name=r)["uintValue"] for r in ("sp", "s2"))
        weapon = r32(run, s2 + 0x34)
        if which == "destroyed":
            w32(run, 0x088C2EC0, r32(run, 0x088C9C18))  # shown from this frame on
            w32(run, 0x088DEDF8, weapon)
        else:
            w32(run, sp + 0x40, weapon if which == "dump2" else 0)
            w32(run, sp + 0x44, weapon)
        run.base = run.ws.call("cpu.status")["us"]
        run.run_to(0.5)  # off the breakpoint, or the next wait ends at once


# system-data boxes: where the game loads the string's address (lui, addiu), and whether it asks Yes / No
DIALOGS = {"delete": (0x782d8, 0x78300, True), "saving": (0x78348, 0x78358, False), "loading": (0x78460, 0x7846c, False)}


def swap_quit_dialog(run, which: str) -> None:
    """The pause menu's "Return to the title?" box shows a system-data message instead: those boxes need a full or
    slow Memory Stick, which the emulator never has."""
    base = 0x08804000 - 128
    hi, lo, asks = DIALOGS[which]
    hi, lo = r32(run, base + hi) & 0xFFFF, r32(run, base + lo) & 0xFFFF
    for i, word in enumerate((0x3C020000 | hi, 0x24420000 | lo, 0, 0, 0)):  # lui v0; addiu v0, v0
        w32(run, base + 0x79174 + 4 * i, word)
    if not asks:
        for at, word in ((0x7819c, 0x00004821), (0x781a4, 0x00003821), (0x781a8, 0x00004021)):  # no options
            w32(run, base + at, word)


def parse_params(s: str) -> dict[str, str]:
    out = {}
    if not s or s == "-":
        return out
    for part in s.split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def parse_checks(s: str) -> list[tuple[int, str, int]]:
    out = []
    if not s or s == "-":
        return out
    for part in s.split(","):
        part = part.strip()
        if "!=" in part:
            a, v = part.split("!=", 1)
            out.append((int(a, 0), "!=", int(v, 0)))
        elif "=" in part:
            a, v = part.split("=", 1)
            out.append((int(a, 0), "=", int(v, 0)))
        else:
            raise ValueError(f"bad proof check {part!r}")
    return out


def check_ram(run, checks: list[tuple[int, str, int]]) -> list[str]:
    fails = []
    for addr, op, want in checks:
        got = r32(run, addr)
        ok = (got != want) if op == "!=" else (got == want)
        if not ok:
            fails.append(f"{addr:#010x}: got {got:#x}, want {op}{want:#x}")
    return fails


def read_scenes(path: Path) -> list[dict]:
    rows = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        ln = ln.split("#", 1)[0].strip()
        if not ln:
            continue
        parts = ln.split("\t")
        if len(parts) < 5:
            raise ValueError(f"{path}: bad line {ln!r}")
        rows.append({
            "scene": parts[0].strip(),
            "kind": parts[1].strip(),
            "params": parse_params(parts[2].strip()),
            "checks": parse_checks(parts[3].strip()),
            "frames": int(parts[4].strip()),
            "raw": ln,
        })
    return rows


def skip_boot_op(run) -> None:
    if not wait_bp(run, PC_BOOT_OP, 2400):
        raise RuntimeError("did not reach boot OP hook 0x0880563C")
    run.ws.call("cpu.setReg", name="pc", value=PC_MAIN_LOOP)


def enter_run_stage(run, stage: int, phase: int, weapons: int = 0xFFFF, cleared_stages: int = 0x3FFF, free_play: int = 0) -> None:
    """Jump straight into run_stage() with initialized new-game defaults."""
    skip_boot_op(run)
    if not wait_bp(run, PC_MAIN_CHECK, 600):
        raise RuntimeError("did not reach main_loop")
    run.ws.call("cpu.setReg", name="pc", value=PC_INIT_NEWGAME)
    if not wait_bp(run, PC_RUN_STAGE_CALL, 600):
        raise RuntimeError("did not reach run_stage call")
    w32(run, ADDR_STAGE_INDEX, stage - 1)
    w32(run, ADDR_RESUME_PHASE, phase)
    w32(run, ADDR_FREE_PLAY, free_play)
    w16(run, ADDR_WEAPONS, weapons)
    w16(run, ADDR_WEAPONS_SYS, weapons)
    w32(run, ADDR_CLEARED_STAGES_CUR, cleared_stages)
    w32(run, ADDR_CLEARED_STAGES_SYS, cleared_stages)


def run_scene(rom: Path, row: dict, out_dir: Path, state_out: Path | None = None, god: bool = False, timeout: int = 240) -> tuple[bool, str]:
    """Cold-boot ROM, warp to scene, verify RAM checks + non-blank shot, optionally write savestate."""
    emu = psp.find_emu(None)
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    kind = row["kind"]
    p = row["params"]
    extra = []
    ms = str(out_dir / "memstick")
    if "sav" in p:
        sav_path = ROOT / p["sav"]
        if not sav_path.exists():
            savemod.make_cases(ROOT / "work" / "saves" / "base", ROOT / "work" / "saves", rom)
        psp.seed_saves(ms, str(sav_path))
        extra.append(f"--appendconfig={PLAIN_INI}")

    run = psp.Run(emu, str(rom), str(out_dir), memstick=ms, extra=extra)
    try:
        run.ws.s.settimeout(timeout)
        if kind == "title":
            skip_boot_op(run)
            cleared = int(p.get("cleared", "0"), 0)
            if cleared:
                # Break right after title state 0 sysload returns, before menu layout builds
                if not wait_bp(run, PC_TITLE_AFTER_SYSLOAD, 900):
                    raise RuntimeError("did not reach title sysload return")
                w32(run, ADDR_GAME_CLEARED, 1)
                w32(run, ADDR_CLEARED_STAGES_SYS, 0x3FFF)
                w32(run, ADDR_ALBUM_MASK, 0xFFFFFFFF)
                w16(run, ADDR_WEAPONS_SYS, 0xFFFF)
            run.base = run.ws.call("cpu.status")["us"]
            f = 180
            run.run_to(f)
            f = play_key_seq(run, p.get("keys", ""), f)
            run.run_to(max(f + 60, row["frames"]))

        elif kind == "notice":
            enter_run_stage(run, stage=11, phase=1)
            run.base = run.ws.call("cpu.status")["us"]
            play_key_seq(run, "down,down,down,down,down,circle,wait60", 210)
            run.press({"circle"})
            # Simulate a missing stick at the return from the free-space check.
            if not wait_bp(run, 0x08804000 + 0x76c90 - 128, 300):
                raise RuntimeError("did not reach save space check")
            run.press(set())
            run.ws.call("cpu.setReg", name="v0", value=0x80110381)
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(row["frames"])
        elif kind in ("font_test", "battle_notice"):
            enter_run_stage(run, stage=1, phase=0)
            if not wait_bp(run, PC_FES_SHOWTEXT, 3600):
                raise RuntimeError("did not reach FES")
            # Use the normal draw slot for the game's otherwise uncalled
            # font demo or the combat notification renderer.
            base = 0x08804000 - 128
            entry = 0x229d0 if kind == "font_test" else 0x372e8
            # Temporary PPSSPP-only draw override after render state setup.
            # Load the existing text buffer, y and colour, call, then use
            # the common epilogue. Never written to the ISO.
            words = (0x3c040897, 0x2484fee4, 0x240500df, 0x3c06ff2a,
                     0x0c000000 | ((base + entry) >> 2), 0x34c61ee4,
                     0x08000000 | ((base + 0x565b0) >> 2), 0)
            for i, word in enumerate(words):
                w32(run, base + 0x564f0 + 4 * i, word)
            # Bring both renderers in front of the prologue background.
            if kind == "font_test":
                for at in (0x229f0, 0x22a10):
                    w32(run, base + at, 0x3407fff8)  # ori a3,zero,0xfff8
            else:
                w16(run, base + 0x37320, 0xfff8)
                w16(run, base + 0x37370, 0xfff8)
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(5)
            if kind == "battle_notice":
                w16(run, r32(run, ADDR_FES_TEXT_PTR) + 42, 0)
            run.run_to(row["frames"])
        elif kind == "skill":
            enter_run_stage(run, stage=1, phase=0, cleared_stages=0)
            if not wait_bp(run, PC_FES_SHOWTEXT, 3600):
                raise RuntimeError("did not reach FES")
            run.ws.call("cpu.setReg", name="a0", value=int(p.get("id", "0")))
            run.ws.call("cpu.setReg", name="pc", value=0x08804000 + 0x5806c - 128)
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(row["frames"])
        elif kind == "debug_menu":
            skip_boot_op(run)
            if not wait_bp(run, PC_MAIN_CHECK, 600):
                raise RuntimeError("did not reach main_loop")
            # Invoke the game's test menu after initialization. Substitute
            # the battle debug table at the menu constructor when requested.
            run.ws.call("cpu.setReg", name="pc", value=0x08804000 + 0x72850 - 128)
            if not wait_bp(run, 0x08804000 + 0x725f4 - 128, 600):
                raise RuntimeError("did not reach menu constructor")
            if p.get("battle"):
                run.ws.call("cpu.setReg", name="a0", value=0x08804000 + 0xb5060 + 0xbedcc - 0xb5100)
                run.ws.call("cpu.setReg", name="a1", value=13)
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(row["frames"])
        elif kind == "clear_save":
            skip_boot_op(run)
            if not wait_bp(run, PC_MAIN_CHECK, 600):
                raise RuntimeError("did not reach main_loop")
            run.ws.call("cpu.setReg", name="s0", value=1)
            run.ws.call("cpu.setReg", name="pc", value=PC_CLEAR_SAVE)
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(row["frames"])
            play_key_seq(run, p.get("keys", ""), row["frames"])

        elif kind == "stage_save":
            stage = int(p.get("stage", "2"), 0)
            skip_boot_op(run)
            if not wait_bp(run, PC_MAIN_CHECK, 600):
                raise RuntimeError("did not reach main_loop")
            run.ws.call("cpu.setReg", name="pc", value=PC_INIT_NEWGAME)
            if not wait_bp(run, PC_RUN_STAGE_CALL, 600):
                raise RuntimeError("did not reach run_stage")
            w32(run, ADDR_STAGE_INDEX, stage - 1)
            run.ws.call("cpu.setReg", name="pc", value=PC_PROMPT_SAVE)
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(row["frames"])

        elif kind == "card":
            stage = int(p.get("stage", "1"), 0)
            enter_run_stage(run, stage=stage, phase=0)
            # Stage 1 has a 9-line cold open before ROUNDTITLE; stages 2..14 hit ROUNDTITLE immediately.
            run.ws.call("cpu.breakpoint.add", address=PC_FES_ROUNDTITLE)
            hit = False
            try:
                for _ in range(60):
                    st = run.ws.call("cpu.status")
                    if st["stepping"] and st["pc"] == PC_FES_ROUNDTITLE:
                        hit = True
                        break
                    target = st["us"] + round(45 * psp.FRAME_US)
                    run.ws.call("cpu.runUntilTime", us=target)
                    run.wait_stop(target)
                    st = run.ws.call("cpu.status")
                    if st["pc"] == PC_FES_ROUNDTITLE:
                        hit = True
                        break
                    if stage == 1:
                        # Advance past Stage 1 cold-open dialogue to reach ROUNDTITLE
                        w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
                        run.press({"circle"})
                        t2 = st["us"] + round(6 * psp.FRAME_US)
                        run.ws.call("cpu.runUntilTime", us=t2)
                        run.wait_stop(t2)
                        run.press(set())
            finally:
                run.ws.call("cpu.breakpoint.remove", address=PC_FES_ROUNDTITLE)
            if not hit:
                raise RuntimeError(f"stage {stage}: did not hit ROUNDTITLE")
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(row["frames"])

        elif kind == "prologue":
            stage = int(p.get("stage", "1"), 0)
            skip = int(p.get("skip", "0"), 0)
            enter_run_stage(run, stage=stage, phase=0)
            if not wait_bp(run, PC_FES_SHOWTEXT, 3600):
                raise RuntimeError(f"stage {stage}: did not hit first dialogue")
            run.base = run.ws.call("cpu.status")["us"]
            f = 10
            run.run_to(f)
            w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
            f += 20
            run.run_to(f)
            for _ in range(skip):
                f = tap(run, {"circle"}, f, hold=6, wait=25)
                w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
                f += 20
                run.run_to(f)

        elif kind == "briefing":
            stage = int(p.get("stage", "1"), 0)
            weapons = int(p.get("weapons", "0xffff"), 0)
            enter_run_stage(run, stage=stage, phase=1, weapons=weapons, free_play=int(p.get("free_play", "0")))
            run.base = run.ws.call("cpu.status")["us"]
            f = 210
            run.run_to(f)
            if "wingman" in p:
                w32(run, 0x088ca024, 1)
                w32(run, 0x088ca028, int(p["wingman"]))
            if "enemy" in p:  # the Intel panel's Sphinx Type A gets the name and attacks of another enemy record
                table = 0x08804000 - 0xA0 + 0xB553C
                for field in (0, 28, 32, 36):
                    w32(run, table + field, r32(run, table + 96 * int(p["enemy"]) + field))
            f = play_key_seq(run, p.get("keys", ""), f)
            run.run_to(max(f + 60, row["frames"]))

        elif kind == "battle":
            stage = int(p.get("stage", "1"), 0)
            weapons = int(p.get("weapons", "0xffff"), 0)
            enter_run_stage(run, stage=stage, phase=1, weapons=weapons, free_play=int(p.get("free_play", "0")))
            run.base = run.ws.call("cpu.status")["us"]
            f = 210
            run.run_to(f)
            if "wingman" in p:
                w32(run, 0x088ca024, 1)
                w32(run, 0x088ca028, int(p["wingman"]))
            if "summon" in p:  # the command menu of the final boss fight (Attack, Summon): always take that branch
                w32(run, 0x08804000 + 0x3C54C - 128, 0x10000026)
            # Briefing -> Sortie (Stage 1 wingman is disabled so 3 downs; later stages 4 downs)
            downs = 3 if stage == 1 else 4
            for _ in range(downs):
                f = tap(run, {"down"}, f, hold=6, wait=18)
            f = tap(run, {"circle"}, f, hold=6, wait=45)  # Open sortie confirm ("はい / いいえ", defaults to いいえ)
            f = tap(run, {"left"}, f, hold=6, wait=20)    # Move cursor to はい (Yes)
            f = tap(run, {"circle"}, f, hold=6, wait=30)  # Confirm Yes -> TAKEOFF
            # Wait for 3D battle_loop (0x0883A880), tapping START to skip TAKEOFF cutscene
            run.ws.call("cpu.breakpoint.add", address=PC_BATTLE_LOOP)
            hit = False
            try:
                for _ in range(45):
                    st = run.ws.call("cpu.status")
                    if st["stepping"] and st["pc"] == PC_BATTLE_LOOP:
                        hit = True
                        break
                    target = st["us"] + round(45 * psp.FRAME_US)
                    run.ws.call("cpu.runUntilTime", us=target)
                    run.wait_stop(target)
                    st = run.ws.call("cpu.status")
                    if st["pc"] == PC_BATTLE_LOOP:
                        hit = True
                        break
                    run.press({"start"})
                    t2 = st["us"] + round(6 * psp.FRAME_US)
                    run.ws.call("cpu.runUntilTime", us=t2)
                    run.wait_stop(t2)
                    run.press(set())
            finally:
                run.ws.call("cpu.breakpoint.remove", address=PC_BATTLE_LOOP)
            if not hit:
                raise RuntimeError(f"battle stage {stage}: never reached battle_loop 0x0883A880")
            run.base = run.ws.call("cpu.status")["us"]
            f = 180
            run.run_to(f)
            if int(p.get("dismiss_intro", "1"), 0):
                f = tap(run, {"start"}, f, hold=6, wait=30)
            if god:
                pin_god_hp(run)
            outcome = p.get("outcome", "")
            after = p.get("after", "")
            if outcome == "win":
                w32(run, ADDR_BTL_WIN_FLAG, 1)
                if not wait_bp(run, PC_RESULT_SCREEN, 1800):
                    raise RuntimeError(f"battle stage {stage}: win did not reach Result screen")
                run.base = run.ws.call("cpu.status")["us"]
                run.run_to(180)
                play_key_seq(run, after, 180)
            elif outcome == "lose":
                w32(run, ADDR_BTL_LOSE_FLAG, 1)
                if not wait_bp(run, PC_GAME_OVER, 1800):
                    raise RuntimeError(f"battle stage {stage}: lose did not reach Game Over menu")
                if "quit" in p:  # the free play menu: "Quit" instead of "Title"
                    w32(run, ADDR_FREE_PLAY, 1)
                run.base = run.ws.call("cpu.status")["us"]
                run.run_to(120)
            elif "names" in p:  # the notice with each of these weapon records' names, lent to the Arm Blade in hand
                names = 0x08804000 - 0xA0 + 0xBCCF4
                arm_blade = names + 0x9C * 28
                for n in p["names"].split("+"):
                    w32(run, arm_blade, r32(run, names + 0x9C * int(n)))
                    battle_notice(run, "destroyed")
                    run.shot(f"k{int(n):06}.png")
            elif "notice" in p:
                battle_notice(run, p["notice"])
                run.shot("k0.png")  # it is gone by the final shot
            elif "hold" in p:
                run.press({p["hold"]})
                run.run_to(f + 50)
            elif after:
                if "dialog" in p:
                    swap_quit_dialog(run, p["dialog"])
                f = play_key_seq(run, after, f)
                f += 45
                run.run_to(f)

        elif kind == "post_battle":
            stage = int(p.get("stage", "1"), 0)
            rank = int(p.get("rank", "4"), 0)
            enter_run_stage(run, stage=stage, phase=0)
            if not wait_bp(run, PC_AFTER_FES_LOAD, 1800):
                raise RuntimeError("did not reach post-fes_load")
            w32(run, ADDR_STAGE_RANKS + (stage - 1) * 4, rank)
            w32(run, ADDR_BATTLE_RES, 0)
            w32(run, ADDR_FREE_PLAY, 0)
            run.ws.call("cpu.setReg", name="pc", value=PC_POST_BATTLE_ENTRY)
            if not wait_bp(run, PC_FES_SHOWTEXT, 2400):
                raise RuntimeError(f"stage {stage} rank {rank}: did not hit RESULT dialogue")
            run.base = run.ws.call("cpu.status")["us"]
            run.run_to(10)
            w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
            run.run_to(30)

        elif kind == "interval":
            stage = int(p.get("stage", "1"), 0)
            enter_run_stage(run, stage=stage, phase=2)
            if "route" in p:  # route flag 1 gives stage 9 its other interval, at the Neo UN base
                w32(run, ADDR_ROUTE_FLAGS, 1 << 8 * int(p["route"]))
            run.base = run.ws.call("cpu.status")["us"]
            f = 210
            run.run_to(f)
            if "keys" in p:
                f = play_key_seq(run, p["keys"], f)
                # Wait for dialogue box if opening a character talk
                if any(a == ADDR_FES_TEXT_PTR for a, _, _ in row["checks"]):
                    if r32(run, ADDR_FES_TEXT_PTR) == 0:
                        if wait_bp(run, PC_FES_SHOWTEXT, 1800):
                            run.base = run.ws.call("cpu.status")["us"]
                            run.run_to(10)
                            w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
                            run.run_to(30)
                    else:
                        w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
                        run.run_to(f + 20)
            else:
                run.run_to(max(f + 30, row["frames"]))

        elif kind == "ending":
            stage = int(p.get("stage", "14"), 0)
            skip_movie = int(p.get("skip_movie", "1"), 0)
            enter_run_stage(run, stage=stage, phase=0)
            if not wait_bp(run, PC_AFTER_FES_LOAD, 1800):
                raise RuntimeError("did not reach post-fes_load")
            w32(run, ADDR_BATTLE_RES, 0)
            w32(run, ADDR_FREE_PLAY, 0)
            run.ws.call("cpu.setReg", name="pc", value=PC_POST_BATTLE_ENTRY)
            if not skip_movie:
                # Let ENDING_A/B.PMF play into credits frames
                run.base = run.ws.call("cpu.status")["us"]
                run.run_to(row["frames"])
            else:
                # Skip the unskippable ENDING_A/B.PMF call cleanly to enter FES "ENDING"
                skip_from, skip_to = (PC_SKIP_END_A_FROM, PC_SKIP_END_A_TO) if stage == 14 else (PC_SKIP_END_B_FROM, PC_SKIP_END_B_TO)
                if not wait_bp(run, skip_from, 600):
                    raise RuntimeError(f"ending stage {stage}: did not reach movie call {skip_from:#x}")
                run.ws.call("cpu.setReg", name="pc", value=skip_to)
                if stage == 14:
                    # Route A ENDING is a CG-only epilogue (fade in 60f, hold 150f, fade out 60f; no dialogue)
                    run.base = run.ws.call("cpu.status")["us"]
                    run.run_to(row["frames"])
                else:
                    # Route B ENDING plays epilogue dialogue
                    if not wait_bp(run, PC_FES_SHOWTEXT, 1800):
                        raise RuntimeError(f"ending stage {stage}: did not reach ENDING epilogue dialogue")
                    run.base = run.ws.call("cpu.status")["us"]
                    run.run_to(10)
                    w32(run, ADDR_FES_TYPEWRITER, 0x7FFFFFFF)
                    run.run_to(30)
        else:
            raise ValueError(f"unknown scene kind {kind!r}")

        fails = check_ram(run, row["checks"])
        fin = run.shot("final.png")
        if psp.blank(fin):
            return False, "blank final frame"
        if fails:
            return False, "RAM check failed: " + "; ".join(fails)
        if state_out is not None:
            run.save_state(str(state_out))
        return True, "ok"
    except Exception as e:
        return False, str(e)
    finally:
        run.close()


def verify_sav_case(rom: Path, case_dir: Path, out_dir: Path, timeout: int = 240) -> tuple[bool, str]:
    """Boot ROM cold with an edited save case, load via Title -> Continue -> Slot 1, verify RAM + non-blank shot."""
    game_data = case_dir / "ULJS00006001" / "DATA.BIN"
    if not game_data.exists():
        return False, f"missing {game_data}"
    info = savemod.parse_game(game_data.read_bytes())
    if not info["checksum_ok"]:
        return False, "invalid DATA.BIN checksum"
    want_stage = info["stage_index"]
    want_phase = info["resume_phase"]

    emu = psp.find_emu(None)
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    ms = str(out_dir / "memstick")
    psp.seed_saves(ms, str(case_dir))
    run = psp.Run(emu, str(rom), str(out_dir), memstick=ms, extra=[f"--appendconfig={PLAIN_INI}"])
    try:
        run.ws.s.settimeout(timeout)
        skip_boot_op(run)
        run.base = run.ws.call("cpu.status")["us"]
        f = 210
        run.run_to(f)
        # Title menu items: 0=New Game, 1=Continue, 2=Sound Config[, 3=Omake if game_cleared=1]
        f = tap(run, {"down"}, f, hold=6, wait=20)
        # Select Continue -> PSP load dialog -> select slot 1 -> Yes -> OK
        f = tap(run, {"circle"}, f, hold=6, wait=120)
        f = tap(run, {"circle"}, f, hold=6, wait=90)
        f = tap(run, {"left"}, f, hold=6, wait=25)
        f = tap(run, {"circle"}, f, hold=6, wait=150)
        f = tap(run, {"circle"}, f, hold=6, wait=240)
        fin = run.shot("final.png")
        got_stage = r32(run, ADDR_STAGE_INDEX)
        if psp.blank(fin):
            return False, "blank final frame after load"
        if got_stage != want_stage:
            return False, f"loaded stage_index={got_stage}, want {want_stage} (phase={want_phase})"
        return True, f"ok (stage={got_stage+1}, phase={want_phase})"
    except Exception as e:
        return False, str(e)
    finally:
        run.close()


def same_pictures(out: Path, rows: list[dict]) -> list[list[str]]:
    by: dict[bytes, list[str]] = {}
    for r in rows:
        p = out / f"{r['scene']}.png"
        if p.exists():
            by.setdefault(p.read_bytes(), []).append(r["scene"])
    return [g for g in by.values() if len(g) > 1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("regen")
    p_reg.add_argument("scenes", default="tools/debug/scenes.tsv")
    p_reg.add_argument("--rom", required=True)
    p_reg.add_argument("--out", required=True)
    p_reg.add_argument("--jobs", type=int, default=3)
    p_reg.add_argument("--resume", action="store_true")
    p_reg.add_argument("--only", help="comma-separated subset of scene names")
    p_reg.add_argument("--god", action="store_true")
    p_reg.add_argument("--sav-cases", help="glob of edited save folders to boot-check")
    p_reg.add_argument("--verify-viewer", action="store_true", help="also run tools/debug/viewer.py --verify")

    p_run = sub.add_parser("run")
    p_run.add_argument("scene")
    p_run.add_argument("--scenes", default="tools/debug/scenes.tsv")
    p_run.add_argument("--rom", required=True)
    p_run.add_argument("--out", required=True)
    p_run.add_argument("--god", action="store_true")

    a = ap.parse_args(argv)
    rom = Path(a.rom).resolve()
    if a.cmd == "run":
        rows = {r["scene"]: r for r in read_scenes(Path(a.scenes))}
        if a.scene not in rows:
            sys.exit(f"unknown scene {a.scene!r}")
        out = Path(a.out).resolve()
        ok, msg = run_scene(rom, rows[a.scene], out, state_out=out / f"{a.scene}.ppst", god=a.god)
        print(f"{a.scene}: {'OK' if ok else 'FAIL'} - {msg}")
        return 0 if ok else 1

    rows = read_scenes(Path(a.scenes))
    if a.only:
        want = {x.strip() for x in a.only.split(",") if x.strip()}
        rows = [r for r in rows if r["scene"] in want]
        if not rows:
            sys.exit(f"no scenes matched --only {a.only!r}")

    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rom_mtime = max(rom.stat().st_mtime, Path(__file__).stat().st_mtime)

    def do_scene(r):
        name = r["scene"]
        done_st = out / f"{name}.ppst"
        done_png = out / f"{name}.png"
        rdir = out / "_run" / name
        stamp = rdir / "scene.txt"
        if (a.resume and done_st.exists() and done_png.exists() and stamp.exists()
                and done_st.stat().st_mtime >= rom_mtime and stamp.read_text(encoding="utf-8") == r["raw"]):
            return name, True, "cached"
        ok, msg = run_scene(rom, r, rdir, state_out=rdir / f"{name}.ppst", god=a.god)
        if not ok:
            return name, False, f"{msg} ({rdir})"
        shutil.move(str(rdir / f"{name}.ppst"), str(done_st))
        shutil.copy(str(rdir / "final.png"), str(done_png))
        stamp.write_text(r["raw"], encoding="utf-8")
        return name, True, msg

    misses = []
    t0 = time.time()
    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        futs = [ex.submit(do_scene, r) for r in rows]
        for n, f in enumerate(as_completed(futs), 1):
            name, ok, msg = f.result()
            print(f"[{n}/{len(rows)}] {name}: {'ok' if ok else 'MISS'} ({msg})", flush=True)
            if not ok:
                misses.append(f"{name}: {msg}")

    sav_dirs = []
    if a.sav_cases:
        sav_dirs = sorted(Path(p) for p in glob.glob(a.sav_cases) if Path(p).is_dir())
        if not sav_dirs:
            # Auto-generate standard cases if using default work/saves/case_*
            savemod.make_cases(ROOT / "work" / "saves" / "base", ROOT / "work" / "saves", rom)
            sav_dirs = sorted(Path(p) for p in glob.glob(a.sav_cases) if Path(p).is_dir())
        if not sav_dirs:
            sys.exit(f"--sav-cases {a.sav_cases}: no folders found")

        def do_sav(d):
            sdir = out / "_sav" / d.name
            done_png = sdir / "final.png"
            stamp = sdir / "ok.txt"
            data_mtime = max(rom_mtime, (d / "ULJS00006001" / "DATA.BIN").stat().st_mtime)
            if a.resume and done_png.exists() and stamp.exists() and done_png.stat().st_mtime >= data_mtime:
                return d.name, True, "cached"
            ok, msg = verify_sav_case(rom, d, sdir)
            if ok:
                stamp.write_text(msg, encoding="utf-8")
            return d.name, ok, msg

        with ThreadPoolExecutor(max(1, a.jobs)) as ex:
            futs = [ex.submit(do_sav, d) for d in sav_dirs]
            for n, f in enumerate(as_completed(futs), 1):
                name, ok, msg = f.result()
                print(f"[sav {n}/{len(sav_dirs)}] {name}: {'ok' if ok else 'MISS'} ({msg})", flush=True)
                if not ok:
                    misses.append(f"sav/{name}: {msg}")

    dups = same_pictures(out, rows)
    for g in dups:
        print("SAME PICTURE:", *g)
        misses.append("identical proof shots: " + ", ".join(g))

    if a.verify_viewer:
        import subprocess
        vdir = out / "_viewer_verify"
        rc = subprocess.run([
            sys.executable, "-X", "utf8", str(Path(__file__).resolve().parent / "viewer.py"),
            "--rom", str(rom), "--out", str(vdir), "--verify",
        ]).returncode
        if rc != 0:
            misses.append(f"viewer.py --verify exited {rc}")

    total = len(rows) + len(sav_dirs)
    print(f"{total - len(misses)}/{total} ok in {time.time() - t0:.1f}s -> {out}")
    for m in misses:
        print("MISS:", m)
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main())
