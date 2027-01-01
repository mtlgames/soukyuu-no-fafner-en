"""Redraw the Japanese textures of docs/re/graphics.md in English: verified disc -> gfx/out/<member path>.png.

    python -X utf8 tools/gfx.py [--only NAME]      needs Pillow and the ROM; the results are committed
    python -X utf8 tools/gfx.py --check            gfx/out/ is the current redraw of every gfx/survey.tsv row

Edit the wording in the tables below. encode() is what the build calls.
"""
import argparse
import io
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import extract
import gim
import iso9660
import pidx

ROOT = extract.ROOT
OUT = ROOT / "gfx/out"
FONTS = {
    "card": ("playfairdisplay/PlayfairDisplay-wght.ttf", 900),
    "serif": ("crimsontext/CrimsonText-Bold.ttf", None),
    "sans": ("sairasemicondensed/SairaSemiCondensed-Bold.ttf", None),
    "narrow": ("sairaextracondensed/SairaExtraCondensed-Bold.ttf", None),
    "logo": ("cinzel/Cinzel-wght.ttf", 900),
    "black": ("pirataone/PirataOne-Regular.ttf", None),
    "pixel": ("tiny5/Tiny5-VF.ttf", None),  # drawn on an 8 px grid
}
TITLE = "data/menu/title/"
MENU = {"ti_men0": "New Game", "ti_men1": "Advance Mode", "ti_men2": "Continue", "ti_men3": "Sound Settings",
        "ti_men4": "Extras", "ti_men5": "Album", "ti_men6": "Music Player", "ti_men7": "Free Play"}
HEADS = {"omke_00": "Album", "omke_01": "Music Player", "omke_02": "Free Play", "omke_06": "Extras",
         "omke_09": "Sound Settings"}
RESULTS = {"rslt_02": "Fafner Damage", "rslt_03": "Island Damage", "rslt_04": "Enemy Kills"}
PLATES = {"imit_bk00": "Tatsumiya Island", "imit_bk01": "Alvis", "imit_bk02": "Burg", "imit_bk03": "Shelter",
          "imit_bk04": "Devilray", "imit_bk05": "Neo UN Base"}
CARDS = ["Paradise", "Battlefield", "Lindwurm", "Comrades", "New Foes", "Departure", "The Trap", "Ruins", "Assault",
         "Sein", "The Return", "The End", "Homeland", "Soaring"]
SCROLL = ["A calm mind,", "a steady hand."]
RULES = ["Dojo Rules", "1. Bow first", "2. Stay calm", "3. Train hard"]


@cache
def members():
    """{path: bytes} of the loose archives, plus the disc's own icon."""
    out = {}
    with extract.ISO.open("rb") as disc:
        for path, lba, size, _ in iso9660.listing(disc):
            if path.endswith(("/FAFNIR.DAT", "/CHARA.DAT")):
                disc.seek(lba * 2048)
                data = disc.read(size)
                out.update((name, data[start:start + length]) for name, start, length, _ in pidx.entries(data))
            elif path.endswith("/ICON0.PNG"):
                disc.seek(lba * 2048)
                out[path] = disc.read(size)
    return out


def source(path):
    data = members()[path]
    if path.lower().endswith(".png"):
        return Image.open(io.BytesIO(data)).convert("RGBA")
    w, h, rows = gim.to_rgba(data, gim.parse(data)[0])
    return Image.frombytes("RGBA", (w, h), b"".join(rows))


def mask(text, font, size, width=None, height=None, tracking=0):
    """Coverage of text cropped to its ink. Above 11 px antialiased, squeezed to width and stretched to height when
    given. Up to 11 px hard-edged at native size: smoothing loses thin strokes in the palette."""
    name, weight = FONTS[font]
    if size <= 11:
        face = ImageFont.truetype(str(ROOT / "fonts" / name), size)
        flat = Image.new("L", (int(face.getlength(text)) + 20, size * 3), 0)
        pen = ImageDraw.Draw(flat)
        pen.fontmode = "1"
        pen.text((10, size), text, 255, face)
        flat = flat.crop(flat.getbbox())
        assert not width or flat.width <= width, f"{text}: {flat.width} px, {width} free"
        return flat
    face = ImageFont.truetype(str(ROOT / "fonts" / name), size * 8)
    if weight:
        face.set_variation_by_axes([weight])
    x, big = 40, Image.new("L", (int(face.getlength(text)) + 80 + tracking * 8 * len(text) + size * 8, size * 16), 0)
    pen = ImageDraw.Draw(big)
    if tracking:
        for ch in text:
            pen.text((x, size * 2), ch, 255, face)
            x += face.getlength(ch) + tracking * 8
    else:
        pen.text((x, size * 2), text, 255, face)
    big = big.crop(big.getbbox())
    w, h = big.width / 8, big.height / 8
    if width and w > width:
        w = width
    return big.resize((max(1, round(w)), height or max(1, round(h))), Image.LANCZOS)


def rise(text, font, pt):
    """Height of the ink above the baseline."""
    return mask("".join(c for c in text if c not in "gjpqy,") or "x", font, pt).height


def ink(size, m, at, colour):
    """Layer of one colour with m as its alpha at the given corner."""
    alpha = Image.new("L", size, 0)
    alpha.paste(m, at)
    layer = Image.new("RGBA", size, (*colour, 0))
    layer.putalpha(alpha)
    return layer


def label(size, text, font, pt, colour, align="center", blank=(255, 255, 255, 0), baseline=None):
    """One line on a transparent texture. The baseline is shared by a label class, whatever its descenders."""
    w, h = size
    m = mask(text, font, pt, w - 2)
    cap = mask("H", font, pt).height
    base = baseline or (h + cap) // 2
    up = rise(text, font, pt)
    x = (w - m.width) // 2 if align == "center" else 1
    out = Image.new("RGBA", size, blank)
    return Image.alpha_composite(out, ink(size, m, (x, base - up), colour))


def plate(im, text):
    """Interval map name tag: flat fill at x354..475, y4..28 inside a two-pixel border."""
    im.paste((*im.getpixel((356, 6))[:3], 255), (354, 4, 476, 29))
    m = mask(text, "sans", 15, 114)
    x, y = 353 + (124 - m.width) // 2, 22 - rise(text, "sans", 15)
    im.alpha_composite(ink(im.size, m, (x + 1, y + 1), (1, 45, 99)))
    im.alpha_composite(ink(im.size, m, (x, y), (255, 255, 255)))
    return im


def card(size, text):
    """Chapter card. The game centres the 384x192 texture under OPERATION n."""
    w, h = size
    m = mask(text.upper(), "card", 60, w - 12, 136)
    return Image.alpha_composite(Image.new("RGBA", size, (255, 255, 255, 0)),
                                 ink(size, m, ((w - m.width) // 2, 28), (255, 255, 255)))


def logo(size=(480, 144)):
    """FAFNER in the original's indigo-to-blue lettering with a white rim and cyan glow, blackletter subtitle."""
    big = mask("FAFNER", "logo", 74, 370, 74, tracking=3)
    top = mask("in the Azure", "serif", 25)
    sub = mask("Dead Aggressor", "black", 25)
    full = Image.new("L", size, 0)
    x = (size[0] - big.width) // 2
    full.paste(big, (x, 22))
    stroke = Image.new("L", size, 0)
    pen = ImageDraw.Draw(stroke)
    pen.polygon([(28, 40), (x + 40, 36), (x + 40, 41)], fill=255)
    pen.polygon([(size[0] - 28, 78), (x + big.width - 44, 75), (x + big.width - 44, 80)], fill=255)
    full = ImageChops.lighter(full, stroke)
    small = Image.new("L", size, 0)
    small.paste(top, (x + 24, 101))
    small.paste(sub, (x + big.width - sub.width - 20, 102))
    both = ImageChops.lighter(full, small)
    out = Image.new("RGBA", size, (120, 215, 255, 0))
    wide = both.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, int(v * 1.3)))
    glow = Image.new("RGBA", size, (150, 225, 255, 0))
    glow.putalpha(wide)
    out = Image.alpha_composite(out, glow)
    rim = both.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    out = Image.alpha_composite(out, ink(size, rim, (0, 0), (255, 255, 255)))
    fill = Image.new("RGBA", size)
    pen = ImageDraw.Draw(fill)
    for y in range(size[1]):
        t = min(1, max(0, (y - 20) / 100))
        pen.line([(0, y), (size[0], y)], (int(92 - 50 * t), int(40 + 70 * t), int(190 + 40 * t), 255))
    fill.putalpha(both)
    return Image.alpha_composite(out, fill)


def heal(im, bad, rounds=400):
    """Replace the masked pixels by colour diffused in from their surroundings."""
    base = im.convert("RGB")
    keep = bad.point(lambda v: 0 if v else 255)
    # Coarse to fine: averages of the known pixels, then smoothing inside the hole only.
    out = base.copy()
    for r in (24, 12, 6, 3):
        weight = keep.filter(ImageFilter.GaussianBlur(r))
        known = Image.composite(base, Image.new("RGB", im.size), keep).filter(ImageFilter.GaussianBlur(r))
        w, k = weight.load(), known.load()
        o, b = out.load(), bad.load()
        for y in range(im.height):
            for x in range(im.width):
                if b[x, y] and w[x, y] > 24:
                    o[x, y] = tuple(min(255, v * 255 // w[x, y]) for v in k[x, y])
    for _ in range(6):
        out = Image.composite(out.filter(ImageFilter.GaussianBlur(1.5)), out, bad)
    out = out.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def grown(im, test, box, by):
    """Mask of the pixels inside box for which test(r, g, b) holds, grown by some pixels."""
    m, px = Image.new("L", im.size, 0), im.convert("RGB").load()
    mp = m.load()
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if test(*px[x, y]):
                mp[x, y] = 255
    return m.filter(ImageFilter.MaxFilter(by * 2 + 1))


def place(im, layer, at):
    canvas = Image.new("RGBA", im.size, (0, 0, 0, 0))
    canvas.paste(layer, at)
    return Image.alpha_composite(im, canvas)


def signed(im, box, text, font, pt, colour, angle=0.0, width=None, centre=None):
    m = mask(text, font, pt, width or box[2] - box[0])
    if angle and pt <= 11:  # shift whole columns, so hard edges stay hard
        rise = math.tan(math.radians(angle))
        flat, m = m, Image.new("L", (m.width, m.height + math.ceil(m.width * rise)), 0)
        for x in range(m.width):
            m.paste(flat.crop((x, 0, x + 1, flat.height)), (x, round((m.width - 1 - x) * rise)))
    elif angle:
        big = m.resize((m.width * 4, m.height * 4), Image.LANCZOS)
        m = big.rotate(angle, Image.BICUBIC, expand=True)
        m = m.resize((max(1, m.width // 4), max(1, m.height // 4)), Image.LANCZOS)
    cx, cy = centre or ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2)
    return Image.alpha_composite(im, ink(im.size, m, (cx - m.width // 2, cy - m.height // 2), colour))


def wipe(im, box, keep=lambda r, g, b: False):
    """Paint the brush strokes inside box over with the paper colour of their row.
    Returns the image and the mask of its paper; pixels for which keep(r, g, b) holds are in front of it."""
    front = grown(im, keep, box, 1)
    px, fp = im.convert("RGB").load(), front.load()
    free = Image.new("L", im.size, 0)
    free.paste(255, box)
    free = ImageChops.subtract(free, front)
    paper = []
    for y in range(box[1], box[3]):
        row = sorted((px[x, y] for x in range(box[0], box[2]) if not fp[x, y]), key=sum, reverse=True)
        paper.append(row[len(row) // 8])
    ink_, fill = Image.new("L", im.size, 0), im.copy()
    ip, out = ink_.load(), fill.load()
    for n, y in enumerate(range(box[1], box[3])):
        near = paper[max(0, n - 2):n + 3]
        tone = tuple(sum(c) // len(near) for c in zip(*near))
        for x in range(box[0], box[2]):
            ip[x, y] = 255 if sum(px[x, y]) < sum(tone) - 24 else 0
            out[x, y] = (*tone, out[x, y][3])
    ink_ = ImageChops.multiply(ink_.filter(ImageFilter.MaxFilter(3)), free)
    return Image.composite(fill, im, ink_), free


def brush(im, free, text, font, pt, colour, at, down=0):
    """Ink on the wiped paper only, from the left end of the baseline.
    down: the length in pixels of a line that runs down the scroll, from its top left corner instead."""
    m = mask(text, font, pt, down or None)
    if down:
        m = m.transpose(Image.ROTATE_270)
    else:
        at = at[0], at[1] - rise(text, font, pt)
    layer = ink(im.size, m, at, colour)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), free))
    return Image.alpha_composite(im, layer)


def dojo():
    """The Kaname dojo from two sides. Its writing is mock calligraphy apart from the plaque 要流, so the rules and
    the scroll are invented; both views say the same."""
    path = "data/character/bg_tat_gym.gim"
    im = source(path)
    box = (140, 55, 272, 86)
    im = heal(im, grown(im, lambda r, g, b: r + g + b < 170, box, 1))
    im = signed(im, box, "KANAME STYLE", "serif", 23, (38, 24, 18), width=118)
    im, free = wipe(im, (185, 108, 212, 198))
    for x, text in ((199, SCROLL[0]), (186, SCROLL[1])):
        im = brush(im, free, text, "serif", 14, (48, 46, 40), (x, 112), down=82)
    im, free = wipe(im, (322, 64, 385, 103))
    for n, text in enumerate(RULES):
        im = brush(im, free, text, "pixel", 8, (72, 70, 62), (330, 73 + 9 * n))
    yield path, im

    path = "data/character/end_sak.gim"

    def hair(r, g, b):
        return r > g + 3 and r < 190
    im, free = wipe(source(path), (77, 0, 128, 38), hair)
    im = brush(im, free, "KANAME", "serif", 62, (8, 18, 26), (84, 35))
    im, free = wipe(im, (101, 98, 147, 252), hair)
    for x, text in ((126, SCROLL[0]), (103, SCROLL[1])):
        im = brush(im, free, text, "serif", 24, (44, 66, 70), (x, 132), down=116)
    im, free = wipe(im, (320, 21, 422, 76))
    for n, text in enumerate(RULES):
        im = brush(im, free, text, "sans", 12, (92, 100, 88), (328, 33 + 13 * n))
    yield path, im


def scenes():
    """Text on artwork, and the logo over pictures."""
    im = source(f"{TITLE}ti_copy.gim")
    yield f"{TITLE}ti_copy.gim", label(im.size, "© XEBEC, Tatsumiya Island Town Hall    © BANDAI 2005", "sans", 12,
                                       (255, 255, 255), baseline=10)

    path = "data/battle/interface/2d/areagai0.gim"
    im = source(path)
    im.paste((168, 0, 31, 127), (27, 5, 101, 20))
    yield path, signed(im, (27, 5, 101, 20), "OUT OF AREA", "narrow", 15, (255, 254, 0))

    # Unused by the chapter card, which draws OPERATION n with the font: the kana placeholder and the number frame.
    for n in range(14):
        path = f"data/menu/rat/cp_{n:02}_b.gim"
        if path in members():
            im = source(path)
            yield path, Image.new("RGBA", im.size, (255, 255, 255, 0))
    path = "data/menu/rat/cp_00.gim"
    yield path, label(source(path).size, "No.", "serif", 28, (255, 255, 255), align="left", baseline=26)

    yield from dojo()

    path = "data/character/bg_tat_town_2.gim"
    im = source(path)
    ImageDraw.Draw(im).polygon([(168, 126), (228, 118), (228, 141), (168, 148)], fill=(214, 209, 182, 255))
    im = signed(im, (168, 118, 228, 148), "Candy & Toys", "pixel", 8, (90, 80, 70), 6, 48, (198, 128))
    yield path, signed(im, (168, 118, 228, 148), "NISHIO STORE", "narrow", 14, (40, 74, 122), 6, 54, (198, 138))

    sky = source(f"{TITLE}ti_back.gim")
    full = place(sky, logo(), (0, 62))
    yield "data/extra/back.png", full
    yield "data/extra/icon.png", full.resize((144, 80), Image.LANCZOS)
    icon = source("data/extra/icon0.png")
    icon = heal(icon, grown(icon, lambda r, g, b: b > 130 and b > r + 25, (0, 40, 144, 80), 2))
    icon = place(icon, logo().resize((144, 43), Image.LANCZOS), (0, 38))
    yield "data/extra/icon0.png", icon
    yield "/PSP_GAME/ICON0.PNG", icon

    path = "data/menu/interval/background/imit_bk06.gim"
    im = source(path)
    # two boxes: the bright swirl above the logo's right half is not lettering
    ink = [grown(im, lambda r, g, b: b > g + 12 or r + g + b > 560, box, 4)
           for box in ((110, 152, 300, 244), (300, 166, 480, 244))]
    im = heal(im, ImageChops.lighter(*ink))
    yield path, place(im, logo().resize((360, 108), Image.LANCZOS), (118, 136))


def draw():
    """(member path, image) for every row."""
    for name, text in MENU.items():
        path = f"{TITLE}{name}.gim"
        yield path, label(source(path).size, text, "serif", 16, (255, 255, 255), baseline=12)
    for name, text in HEADS.items():
        path = f"{TITLE}{name}.gim"
        size = source(path).size
        yield path, label(size, text, "sans", 14, (0, 0, 126), baseline=size[1] - 4)
    for name, text in RESULTS.items():
        path = f"data/menu/result/{name}.gim"
        yield path, label(source(path).size, text, "sans", 17, (1, 254, 192), baseline=15)
    for name, text in PLATES.items():
        path = f"data/menu/interval/background/{name}.gim"
        yield path, plate(source(path), text)
    for n, text in enumerate(CARDS):
        path = f"data/menu/rat/cp_{n:02}_a.gim"
        yield path, card(source(path).size, text)
    yield f"{TITLE}ti_logo.gim", logo()
    yield from scenes()


def encode(path, original):
    """The game's bytes for a committed redraw."""
    png = OUT / f"{path.lstrip('/')}.png"
    if path.lower().endswith(".png"):
        return png.read_bytes()
    im = Image.open(png).convert("RGBA")
    raw = im.tobytes()
    rows = [raw[y * im.width * 4:(y + 1) * im.width * 4] for y in range(im.height)]
    return gim.encode(original, gim.parse(original)[0], rows)


def survey():
    """{member path: "redraw" or "keep"} from gfx/survey.tsv."""
    lines = (ROOT / "gfx/survey.tsv").read_text("utf-8").splitlines()
    rows = [line.split("\t") for line in lines if line and not line.startswith("#")]
    assert all(len(r) == 3 and r[1] in ("redraw", "keep") and r[2] for r in rows), "gfx/survey.tsv: bad row"
    return {path: action for path, action, _ in rows}


def check():
    """What stops gfx/out/ from being the current redraw of every survey row."""
    rows = survey()
    want = {path for path, action in rows.items() if action == "redraw"}
    have = {png.relative_to(OUT).as_posix().removesuffix(".png") for png in OUT.rglob("*.png")}
    have = {path if path in members() else "/" + path for path in have}
    out = [f"{path}: in gfx/survey.tsv but not on the disc" for path in rows if path not in members()]
    out += [f"{path}: no redraw in gfx/out/" for path in sorted(want - have)]
    out += [f"{path}: redraw without a survey row" for path in sorted(have - want)]
    drawn = dict(draw())
    out += [f"{path}: gfx.py draws no such row" for path in sorted(want - drawn.keys())]
    for path in sorted(want & have & drawn.keys() & members().keys()):
        im = Image.open(OUT / f"{path.lstrip('/')}.png").convert("RGBA")
        if im.size != source(path).size:
            out.append(f"{path}: {im.size}, the original is {source(path).size}")
        elif im.tobytes() != drawn[path].convert("RGBA").tobytes():
            out.append(f"{path}: stale, run gfx.py")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", default="")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        bad = check()
        if not bad:
            paths = [path for path, action in survey().items() if action == "redraw"]
            old = [members()[path] for path in paths]
            with ProcessPoolExecutor(6) as pool:  # pure Python, 30 s in one process
                bad = [f"{p}: encodes to the original" for p, a, b in zip(paths, old, pool.map(encode, paths, old)) if a == b]
        print("\n".join(bad) or f"{len(paths)} survey rows redrawn, current and encodable")
        return bool(bad)
    for path, im in draw():
        if args.only in path:
            png = OUT / f"{path.lstrip('/')}.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            im.save(png)
            print(png.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
