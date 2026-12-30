"""Phase 5. Reuse only a matching marker disc and current cold-boot evidence.

    python -X utf8 tools/marker_check.py [--rebuild]
"""
import argparse
import json
import struct
import subprocess
import sys
from pathlib import Path

import extract
import insert
import marker
import skill

ROOT = marker.ROOT
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

ISO = ROOT / "build/fafner_marker.iso"
OUT = marker.PROOF
SCENES = ("stage02,interval_talk,briefing_intel,briefing_equip_list,briefing,weapon_unlock,"
          "interval_map,game_over,omake_bgm,omake_freeplay,sound_config,clear_save_prompt,"
          "between_stage_save,briefing_sortie,result_screen,briefing_victory,briefing_wingman,"
          "omake_album,battle_pause,briefing_system,stage09")


def run(*args):
    subprocess.run([sys.executable, "-X", "utf8", *args], check=True, cwd=ROOT)


def verify_text(changes):
    count = 0
    for bank, src in extract.sources():
        rows = json.loads((ROOT / f"script/{bank}.json").read_text("utf-8"))
        if bank.startswith("stage"):
            marker.battle_groups(src, rows)
        expected = {r["offset"]: text for r, text in marker.probes(rows)}
        count += len(expected)
        if bank == "param":
            assert marker.sfo.read(changes["/PSP_GAME/PARAM.SFO"])["TITLE"][4] == marker.TITLE
            continue
        new = changes[f"data/script/{bank}.fes" if bank.startswith("stage") else build.SYS + "BOOT.BIN"]
        verify_pointers(bank, src, new, expected)
    assert count == 8120
    print(f"{count} markers and structural entries, all references checked", flush=True)


def verify_pointers(bank, src, new, expected):
    """Every reference in the built file `new` reaches its expected text or preserved data.
    -> [(start, end, encoding)], one per reference."""
    stage, reached = bank.startswith("stage"), []
    if stage:
        pool, = struct.unpack_from("<H", src, 18)
        assert len(new) - pool <= 65536
    for s in extract.slots(bank, src):
        if s.box == "data":
            raw = src[s.offset:src.index(0, s.offset) + 1]
        else:
            text = expected[s.offset]
            raw = insert.encode(text) if s.encoding == "cp932" else text.encode() + b"\0"
        for site in s.ptr:
            if stage:
                target = pool + struct.unpack_from("<H", new, site)[0]
            else:
                base = 128 if s.offset < 0xb5100 else 0xb5100
                if isinstance(site, list):
                    target = (base + (struct.unpack_from("<H", new, site[0])[0] << 16)
                              + struct.unpack_from("<h", new, site[1])[0])
                else:
                    target = base + struct.unpack_from("<I", new, site)[0]
            assert new[target:target+len(raw)] == raw, (bank, s.offset, site)
            reached.append((target, target + len(raw), s.encoding))
    return reached


def verify_iso(changes):
    with ISO.open("rb") as disc:
        entries = {p: (l, n) for p, l, n, _ in build.iso9660.listing(disc)}

        def read(path):
            lba, size = entries[path]
            disc.seek(lba * 2048)
            return disc.read(size)

        elf = read(build.SYS + "BOOT.BIN")
        assert elf == changes[build.SYS + "BOOT.BIN"]
        build.original_eboot(read(build.SYS + "EBOOT.BIN"), elf)
        assert read("/PSP_GAME/PARAM.SFO") == changes["/PSP_GAME/PARAM.SFO"]
        dat = read(build.USR + "FAFNIR.DAT")
        index = read(build.USR + "FAFNIR.IDX")
        records = build.pidx.index_records(index)
        for path, expected in changes.items():
            if path.startswith("data/"):
                pos, size = struct.unpack_from("<II", index, records["FAFNIR.DAT", path])
                assert dat[pos:pos+size] == expected, path


def tour():
    for name in ("scenes", "boxes", "firmware"):
        run("tools/debug/warp.py", "regen", f"tools/debug/{name}.tsv", "--rom", ISO,
            "--out", OUT, "--jobs", "3", "--resume", *(["--only", SCENES] if name == "scenes" else []))
    for side in (0, 8, 9, 12, 13):
        off = "2f97" if not side else "36fb" if side < 12 else "2f27"
        folder = OUT / f"view{side}"
        proof = folder / f"s01_0000_{off}.png"
        if not proof.exists() or proof.stat().st_mtime < ISO.stat().st_mtime:
            run("tools/debug/viewer.py", "--rom", ISO, "--out", folder, "--offsets", "0x" + off,
                "--style", "15" if side else "14", *(["--portrait", str(side)] if side else []))
    run("tools/debug/viewer.py", "--rom", ISO, "--out", OUT / "glyph", "--range", "0:4", "--sheet")
    assert len({p.read_bytes() for p in (OUT / "glyph").glob("s01_*.png")}) == 4
    run(Path(skill.SCRIPTS) / "emu.py", ISO, "--out", OUT / "smoke", "--route",
        "tools/routes/boot.txt", "--smoke", "--timeout", "3600")


def widths():
    table = ROOT / "docs/boxes.tsv"
    text = OUT / "text.tsv"
    limits = {}
    for line in table.read_text("utf-8").splitlines():
        if line and not line.startswith("#"):
            group, _, _, shot, rows, _ = line.split("\t")
            assert (OUT / shot).stat().st_mtime >= ISO.stat().st_mtime, shot
            assert group not in limits
            limits[group] = int(rows)
    groups = set()
    for line in text.read_text("utf-8").splitlines():
        if not line.startswith("#"):
            key, group, _, en = line.split("\t")
            groups.add(group)
            assert en.count(r"\n") < limits[group], key
    assert groups == limits.keys(), groups ^ limits.keys()
    print(f"{len(groups)} groups with current shots", flush=True)
    run(Path(skill.SCRIPTS) / "boxes.py", text, table, "--root", OUT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    changes = marker.replacements()
    verify_text(changes)
    if args.rebuild or not ISO.exists():
        build.build(ISO, replacements=changes)
    verify_iso(changes)
    tour()
    widths()
