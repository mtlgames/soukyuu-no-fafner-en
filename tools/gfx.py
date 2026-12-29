"""Redraw the Japanese textures of docs/re/graphics.md in English: verified disc -> gfx/out/<member path>.png.

    python -X utf8 tools/gfx.py [--only NAME]      needs Pillow and the ROM; the results are committed
    python -X utf8 tools/gfx.py --check            every row exists, has the original's size and encodes

Edit the wording in the tables below. encode() is what the build calls.
"""
import argparse
import io
import sys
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
    """Antialiased coverage of text, cropped to its ink, squeezed to width and stretched to height when given."""
    name, weight = FONTS[font]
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
    up = mask("".join(c for c in text if c not in "gjpqy,") or "x", font, pt).height
    x = (w - m.width) // 2 if align == "center" else 1
    out = Image.new("RGBA", size, blank)
    return Image.alpha_composite(out, ink(size, m, (x, base - up), colour))


def plate(im, text):
    """Interval map name tag: flat fill at x354..475, y4..28 inside a two-pixel border."""
    im.paste((*im.getpixel((356, 6))[:3], 255), (354, 4, 476, 29))
    m = mask(text, "sans", 15, 114)
    up = mask("".join(c for c in text if c not in "gjpqy"), "sans", 15).height
    x, y = 353 + (124 - m.width) // 2, 22 - up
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
    if angle:
        big = m.resize((m.width * 4, m.height * 4), Image.LANCZOS)
        m = big.rotate(angle, Image.BICUBIC, expand=True)
        m = m.resize((max(1, m.width // 4), max(1, m.height // 4)), Image.LANCZOS)
    cx, cy = centre or ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2)
    return Image.alpha_composite(im, ink(im.size, m, (cx - m.width // 2, cy - m.height // 2), colour))


def scenes():
    """Text on artwork, and the logo over pictures."""
    im = source(f"{TITLE}ti_copy.gim")
    yield f"{TITLE}ti_copy.gim", label(im.size, "© XEBEC, Tatsumiya Island Town Hall    © BANDAI 2005", "sans", 11,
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

    path = "data/character/bg_tat_gym.gim"
    im = source(path)
    box = (140, 55, 272, 86)
    im = heal(im, grown(im, lambda r, g, b: r + g + b < 170, box, 1))
    yield path, signed(im, box, "KANAME STYLE", "serif", 23, (38, 24, 18), width=118)

    path = "data/character/bg_tat_town_2.gim"
    im = source(path)
    ImageDraw.Draw(im).polygon([(168, 126), (228, 118), (228, 141), (168, 148)], fill=(214, 209, 182, 255))
    im = signed(im, (168, 118, 228, 148), "Candy & Toys", "sans", 8, (90, 80, 70), 6, 48, (198, 127))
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
    im = heal(im, grown(im, lambda r, g, b: b > g + 12 or r + g + b > 560, (110, 140, 480, 244), 4))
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", default="")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        files = sorted(OUT.rglob("*.png"))
        for png in files:
            path = png.relative_to(OUT).as_posix().removesuffix(".png")
            path = path if path in members() else "/" + path
            old = source(path)
            assert Image.open(png).size == old.size, path
            assert encode(path, members()[path]) != members()[path], path
        print(f"{len(files)} redraws encode")
        return 0
    for path, im in draw():
        if args.only in path:
            png = OUT / f"{path.lstrip('/')}.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            im.save(png)
            print(png.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
