"""Contact sheets of every unique texture (GIM and PNG) in the unpacked archives, for the graphics survey.

    python -X utf8 tools/gfxsheets.py DIR [DIR ...] --out work/sweep

Writes OUT/sheet_NNN.png (each cell labelled with a number) and OUT/index.tsv (number, size, copies, path).
"""
import argparse
import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from skill import SKILL

sys.path.append(str(Path(SKILL) / "scripts"))
import gim  # noqa: E402

W, H, LABEL = 1200, 1100, 12


def textures(dirs):
    seen = {}
    for root in dirs:
        for p in sorted(Path(root).rglob("*")):
            if p.suffix.lower() in (".gim", ".png"):
                seen.setdefault(hashlib.md5(p.read_bytes()).hexdigest(), []).append(p)
    return sorted(seen.values(), key=lambda v: (v[0].parent.as_posix(), v[0].name))


def render(path):
    if path.suffix.lower() == ".png":
        return [Image.open(path).convert("RGBA")]
    data = path.read_bytes()
    out = []
    for img in gim.parse(data):
        w, h, rows = gim.to_rgba(data, img)
        out.append(Image.frombytes("RGBA", (w, h), b"".join(rows)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, index, failed = [], [], []
    for n, copies in enumerate(textures(a.dirs)):
        try:
            images = render(copies[0])
        except Exception as e:  # listed in skipped.tsv, so nothing is silently missed
            failed.append(f"{n}\t{copies[0].as_posix()}\t{type(e).__name__}: {e}")
            continue
        for k, im in enumerate(images):
            if max(im.size) < 64:
                im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
            im.thumbnail((W - 8, H - LABEL - 8))
            rows.append((f"{n}" + (f".{k}" if k else ""), im))
        index.append(f"{n}\t{images[0].width}x{images[0].height}\t{len(copies)}\t{copies[0].as_posix()}")

    sheets, sheet, x, y, row_h = 0, None, 0, 0, 0

    def flush():
        nonlocal sheet, sheets
        if sheet is not None:
            sheet.crop((0, 0, W, y + row_h)).save(out / f"sheet_{sheets:03d}.png")
            sheets += 1
            sheet = None

    for label, im in rows:
        cw, ch = max(im.width, 30) + 6, im.height + LABEL + 6
        if x + cw > W:
            x, y, row_h = 0, y + row_h, 0
        if y + ch > H:
            flush()
            x, y, row_h = 0, 0, 0
        if sheet is None:
            sheet = Image.new("RGB", (W, H), (70, 0, 70))
        ImageDraw.Draw(sheet).text((x + 2, y + 1), label, fill=(255, 255, 0))
        back = Image.new("RGBA", im.size, (90, 90, 90, 255))
        back.alpha_composite(im)
        sheet.paste(back.convert("RGB"), (x + 2, y + LABEL))
        x, row_h = x + cw, max(row_h, ch)
    flush()
    (out / "index.tsv").write_text("\n".join(index) + "\n", encoding="utf-8")
    (out / "skipped.tsv").write_text("\n".join(failed) + "\n", encoding="utf-8")
    print(f"{len(index)} textures, {sheets} sheets, {len(failed)} skipped")


if __name__ == "__main__":
    main()
