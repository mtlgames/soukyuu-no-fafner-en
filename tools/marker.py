"""Build full-line stage probes and a key for the shorter executable IDs."""
import json
import re
import struct

import extract
import insert
import iso9660
import pidx
import sfo

ROOT = extract.ROOT
PROOF = ROOT / "work/qa/marker"
TITLE = "[18B][param_00158] Fafner Test"


def fill(label, width):
    return (label + " The quick brown fox jumps over the lazy dog. 0123456789")[:width - 1] + "M"


# The executable IDs are the indices in the verified, address-sorted bank.
# Maximal strings on the routes. Other copies use short IDs to fit the ELF.
STRESS = {
    0x00e: 18, 0x00b: 14, 0x011: 10, 0x028: 18, 0x029: (22, 5),
    0x04d: 26, 0x04e: 20, 0x066: 14, 0x06a: 32, 0x080: 14,
    0x09e: 18, 0x09f: (16, 6), 0x0a0: 18, 0x0a8: 18, 0x0c6: 18,
    0x0d8: 20, 0x0f9: 12, 0x0fa: 14, 0x0fc: 9, 0x100: 7, 0x107: 14,
    0x110: 5, 0x118: 6, 0x119: 8, 0x126: 24, 0x12d: 12, 0x12f: 14,
    0x14d: 8, 0x156: 20, 0x17a: 24, 0x18b: 30, 0x194: 7, 0x197: 8,
    0x199: 11, 0x19a: 16, 0x1a2: 16, 0x1a5: 28, 0x1b0: 10, 0x1b3: 30,
    0x1d5: (28, 3), 0x0ea: 6, 0x07c: 10, 0x1cd: 12,
}


def battle_groups(data, rows):
    mode = 0
    for row in rows:
        if row["box"] != "battle_text":
            continue
        p, = row["ptr"]
        # Portrait command 17, asset, partner, layout, delay. Consecutive
        # lines keep that portrait until another command changes it.
        words = struct.unpack_from("<12H", data, p - 24)
        for i in range(7):
            if words[i] == 23 and words[i + 1] < 360 and words[i + 2] == 65535:
                mode = words[i + 3]
        # Several event continuations re-enter under another actor.
        narrow = mode in (12, 13)
        if row["jp"].count("{br}") == 2:
            narrow = True
        if max(len(s.encode("cp932")) for s in row["jp"].split("{br}")) > 24:
            narrow = False
        if narrow:
            row["box"] = "radio"


def probes(rows):
    for idx, row in enumerate(rows):
        key, box = row["id"], row["box"]
        if box in ("dialogue", "battle_text", "tutorial", "radio"):
            width = {"dialogue": 42, "battle_text": 44, "radio": 24, "tutorial": 38}[box]
            text = fill(f"[{key}]", width)
            if idx == 0 or key in ("s01_2f27", "s01_2f97", "s01_36fb"):
                text += "\n" + fill("0123456789", width)
                if box in ("radio", "tutorial"):
                    text += "\n" + fill("MiWi", width)
            if key in ("s01_1146", "s01_115e", "s01_1191"):
                start = (idx - 1) * 32 + 32
                text = f"[{key}]  double  space\n" + "".join(map(chr, range(start, min(start + 32, 127))))
        elif box == "xmb" or idx == 0x18b:
            text = TITLE
        else:
            text = f"[{idx:03X}]"
            if idx in STRESS:
                budget = STRESS[idx]
                width, n = budget if isinstance(budget, tuple) else (budget, 1)
                text = fill(text, width) + ("\n" + fill("0123", width)) * (n - 1)
            if row["jp"].startswith(("!", "#")):
                text = row["jp"][0] + text
            if "%s" in row["jp"]:
                text += " ".join(re.findall("%s", row["jp"]))
            if row["jp"] == "　":
                text = "  "
            elif row["jp"] == "：":
                text = ":"
        yield row, text


def group(row, idx):
    """Refine the extraction bank by the field actually drawn."""
    box = row["box"]
    if not row["id"].startswith("eboot_"):
        return box
    if box == "name":
        return "pilot" if idx % 2 == 0 else "callname"
    if box in ("weapon", "skill") and "{br}" in row["jp"]:
        return box + "_detail"
    if box == "weapon" and idx >= 0xc1:
        return "weapon_special"
    if box == "mission" and len(row["jp"]) <= 3:
        return "chapter"
    if box == "result" and idx < 0x80:
        return "retry"
    if box == "test" and idx < 0x100:
        return "font_test"
    if box == "battle":
        return "battle_notice" if idx < 0xea else "command" if idx < 0xf0 else "unit"
    if box == "briefing":
        if idx <= 0xfa:
            return "map_keys"
        if 0xfb <= idx <= 0xff or 0x14f <= idx <= 0x151:
            return "stat"
        if 0x100 <= idx <= 0x106:
            return "slot"
        if 0x107 <= idx <= 0x10c:
            return "briefing"
        if idx in (0x115, 0x116):
            return "unlock_stat"
        if idx == 0x117:
            return "unlock_notice"
        if idx == 0x126:
            return "question"
        if idx in (0x121, 0x122, 0x124, 0x125):
            return "equipment_line"
        if idx in (0x11a, 0x10d):
            return "separator"
        if 0x10e <= idx <= 0x114:
            return "category"
        if idx == 0x1dc:
            return "weapon"
        if idx == 0x1dd:
            return "callname"
        if idx in (0x120, 0x123):
            return "enemy"
        return "intel"
    if box == "buttons" and idx >= 0x1b0:
        return "album_keys"
    if box == "message" and idx == 0x146:
        return "unlock_notice"
    if box == "firmware":
        if 0x186 <= idx <= 0x18a:
            return "save_error"
        if idx >= 0x18b:
            return "save_title"
    if box == "system":
        if idx in (0x194, 0x195, 0x196, 0x1cf, 0x1d0):
            return "volume"
        if 0x197 <= idx <= 0x199:
            return "sound_keys"
        if idx in (0x1a2, 0x1a3, 0x1a4):
            return "pause"
        if 0x1d1 <= idx <= 0x1d4:
            return "question"
    return box


def fields(row, idx):
    """Further boxes that draw the same executable string; lint and the marker build share this."""
    out = []
    if group(row, idx) in ("weapon", "weapon_special") and idx <= 0xc7:
        out.append("weapon_intel")
    if group(row, idx) == "weapon":
        out.append("weapon_unlock")
    if 0x10f <= idx <= 0x112:
        out.append("type_intel")
    return out


def visible(text, idx):
    """Expand printf arguments to the longest drawn inputs in cells."""
    args = {0xe7: (16,), 0xe8: (16,), 0xe9: (16, 16), 0x115: (6,),
            0x116: (6,), 0x117: (18,), 0x121: (7, 20), 0x122: (7, 10),
            0x124: (10,), 0x125: (7, 20), 0x146: (18,)}
    if idx in args:
        return text.lstrip("!#") % tuple("W" * n for n in args[idx])
    return text.removeprefix("!").removeprefix("#")


def font_file():
    with extract.ISO.open("rb") as disc:
        lba, size = next((l, n) for path, l, n, _ in iso9660.listing(disc) if path.endswith("/FAFNIR.DAT"))
        disc.seek(lba * 2048)
        dat = disc.read(size)
    path, off, size, _ = next(r for r in pidx.entries(dat) if r[0].endswith("/fontlist.fnt"))
    return {path: insert.font(dat[off:off+size])}


def replacements():
    files = {}
    lines = ["#id\tgroup\tjp\ten"]
    for bank, data in extract.sources():
        rows = json.loads((ROOT / "script" / f"{bank}.json").read_text("utf-8"))
        if bank.startswith("stage"):
            battle_groups(data, rows)
        values = {}
        for idx, (row, text) in enumerate(probes(rows)):
            values[row["offset"]] = text
            jp = row["jp"].replace("{br}", r"\n")
            if bank == "eboot":
                text, jp = visible(text, idx), visible(jp, idx)
            groups = [group(row, idx)]
            if bank == "eboot":
                groups += fields(row, idx)
            for n, field in enumerate(groups):
                key = row["id"] + (f"#{n+1}" if n else "")
                # boxes.py measures the JP against the box it was measured in, its first field only
                lines.append("\t".join([key, field, "" if n else jp, text.replace("\n", r"\n")]))
        if bank == "param":
            files["/PSP_GAME/PARAM.SFO"] = sfo.set_str(data, "TITLE", values[0x158])
        elif bank == "eboot":
            files["/PSP_GAME/SYSDIR/BOOT.BIN"] = insert.executable(data, values)
        else:
            files[f"data/script/{bank}.fes"] = insert.stage(data, values)
    files.update(font_file())
    PROOF.mkdir(parents=True, exist_ok=True)
    (PROOF / "text.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return files
