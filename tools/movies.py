"""English in the movies: takes the burned-in Japanese out of each frame and draws the English of gfx/credits.tsv;
burns the spoken lines of gfx/subtitles.tsv in as subtitles.

    python -X utf8 tools/movies.py render [NAME...]  -> work/movies/NAME.PMF and work/qa/movies/NAME.png (before | after)
    python -X utf8 tools/movies.py check             rows are English and every output is from today's table and code
    python -X utf8 tools/movies.py preview NAME FRAME... -> work/qa/movies/NAME.preview.png (no encoding)

Needs ffmpeg, OpenCV and the unpacked disc in work/iso. replacements() is what the build calls.
"""
import functools
import hashlib
import inspect
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gfx
import pmf

ROOT = Path(__file__).resolve().parents[1]
DISC = ROOT / "work/iso/PSP_GAME/USRDIR/DATA/MOVIE"
WORK = ROOT / "work/movies"
QA = ROOT / "work/qa/movies"
TABLE = ROOT / "gfx/credits.tsv"
SUBS = ROOT / "gfx/subtitles.tsv"
CREDITS = ("OPENING", "ENDING_A", "ENDING_B")
NAMES = (*CREDITS, "MOV_01")
W, H = 480, 272
FPS = 30000 / 1001
# the roll: pixels a frame, frame it stops at, columns its lettering can be in (measured: the strip comes out sharp)
SPEED, STOP, ROLL_X = 1.208, 2626, (36, 476)
# the title: clean sky, letters flying in from, settled at, rays until, ripples into the tree scene until, that scene
PLATE, SKY_REF, FLY, SET, RIPPLE, GONE, TREE = 700, 861, 710, 814, 1028, 1058, 1060
PLATES = {"OPENING": [125, 200, 382, 505], "ENDING_A": [316, 420, 620]}    # frames with the backdrop and no lettering
LOGO_Y = 68                               # top of the 480x144 logo on screen
TITLE_BOX = (76, 202)                      # rows the Japanese title and its glow can be in


# ---- table

def table():
    """[{movie, id, first, last, hold, boxes, rows: [(x, y, align, size, japanese, english)]}]"""
    out = []
    for line in TABLE.read_text("utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        if c[0] == "@":
            block = {"movie": c[1], "id": c[2], "rows": []}
            if len(c) > 3:
                block.update(first=int(c[3]), last=int(c[4]), hold=tuple(map(int, c[5].split("-"))),
                             boxes=[tuple(map(int, b.split(","))) for b in c[6].split()])
            out.append(block)
        else:
            x, y, align, size, ja, en = c
            out[-1]["rows"].append((int(x), int(y), align, int(size), ja, en))
    return out


def blocks(name):
    return [b for b in table() if b["movie"] == name]


# ---- frames

def frames(name):
    """The decoded movie, frames x 272 x 480 x 3."""
    raw = WORK / f"{name}.rgb"
    if not raw.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        part = raw.with_suffix(".part")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(DISC / f"{name}.PMF"), "-an", "-fps_mode", "passthrough",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", str(part)], check=True)
        part.replace(raw)
    return np.memmap(raw, "u1", "r").reshape(-1, H, W, 3)


# ---- English lettering

def lettering(layer_h, rows, style):
    """RGBA float layer (straight alpha) of the rows: white bold serif, blue rim ("glow") or drop shadow."""
    S = 4
    size = (W * S, layer_h * S)
    under, fill = Image.new("L", size, 0), Image.new("L", size, 0)
    pu, pf = ImageDraw.Draw(under), ImageDraw.Draw(fill)
    for x, y, align, pt, _, en in rows:
        right = min([r[0] - 8 for r in rows if r[1] == y and r[0] > x], default=W - 3)
        room = {"l": right - x, "r": x - 3, "c": 2 * min(x, W - x) - 6}[align]
        while True:
            face = ImageFont.truetype(str(ROOT / "fonts" / gfx.FONTS["serif"][0]), pt * S)
            width = face.getlength(en) / S
            if width <= room:
                break
            pt -= 1
            if pt < 13:
                raise ValueError(f"does not fit: {en!r} at {x},{y}")
        left = x - {"l": 0, "r": width, "c": width / 2}[align]
        # one baseline per row: centre of a capital on y
        cap = face.getbbox("H", anchor="ls")
        at = (round(left * S), round(y * S - (cap[1] + cap[3]) / 2))
        pf.text(at, en, 255, face, anchor="ls", stroke_width=1, stroke_fill=255)
        pu.text(at, en, 255, face, anchor="ls", stroke_width=round(1.7 * S), stroke_fill=255)
    small = lambda im: np.asarray(im.resize((W, layer_h), Image.LANCZOS), np.float32) / 255
    u, f = small(under), small(fill)
    if style == "glow":                      # OPENING: blue outline with a soft halo
        dark = np.maximum(u * .95, np.clip(cv2.GaussianBlur(u, (0, 0), 1.8) * 1.1, 0, .75))
        colour = np.array((36, 40, 138), np.float32)
    else:                                    # endings: navy rim and drop shadow to the lower right
        shadow = cv2.warpAffine(u, np.float32([[1, 0, 1.7], [0, 1, 1.7]]), (W, layer_h))
        dark = np.maximum(u * .6, cv2.GaussianBlur(shadow, (0, 0), .8) * .9)
        colour = np.array((18, 18, 52), np.float32)
    a = f + dark * (1 - f)
    rgb = (255 * f[..., None] + colour * (dark * (1 - f))[..., None]) / np.maximum(a, 1e-6)[..., None]
    return np.dstack([rgb, a]).astype(np.float32)


def over(img, layer, alpha=1.):
    a = layer[..., 3:] * alpha
    return img * (1 - a) + layer[..., :3] * a


# ---- where the Japanese is

def grow(core, size=7):
    """Lettering with its outline and shadow (the opening's blue glow reaches further)."""
    m = cv2.dilate(core.astype("u1"), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size)))
    shifted = cv2.warpAffine(m, np.float32([[1, 0, 2], [0, 1, 2]]), (m.shape[1], m.shape[0]), flags=cv2.INTER_NEAREST)
    return (m | shifted) > 0


def strokes(f):
    """Thin bright pixels."""
    gray = cv2.cvtColor(np.asarray(f), cv2.COLOR_RGB2GRAY)
    return (f.min(2) > 150) & (cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, np.ones((11, 11))) > 30)


@functools.lru_cache(None)
def card_parts(name, ident):
    """(core, mask, layer, hold frame) of one card."""
    F = frames(name)
    block = next(b for b in blocks(name) if b["id"] == ident)
    lo, hi = block["hold"]
    seen = range(lo, hi + 1, 3)
    hits = sum(strokes(F[g]).astype(np.float32) for g in seen) / len(seen)
    box = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in block["boxes"]:
        box[y0:y1, x0:x1] = True
    core = (hits > .72) & box
    layer = lettering(H, block["rows"], "glow" if name == "OPENING" else "shadow")
    return core, grow(core, 11 if name == "OPENING" else 7), layer, F[(lo + hi) // 2]


@functools.lru_cache(None)
def roll_parts():
    """(offset of frame 0, mask strip, English strip) of ENDING_B."""
    F = frames("ENDING_B")
    block = next(b for b in blocks("ENDING_B") if b["id"] == "roll")
    off = round(SPEED * STOP)
    hit, seen = np.zeros((off + H, W), np.float32), np.zeros((off + H, 1), np.float32)
    for f in range(0, STOP + 1, 4):
        o = off - roll_offset(f)
        hit[o:o + H] += cv2.dilate(F[f].min(2), np.ones((2, 2))) > 165
        seen[o:o + H] += 1
    core = hit / np.maximum(seen, 1) > .8
    lines = np.zeros_like(core)
    for _, y, *_ in block["rows"]:
        lines[y - 11:y + 11, ROLL_X[0]:ROLL_X[1]] = True
    layer = lettering(off + H, block["rows"], "shadow")
    return off, grow(core & lines), layer


def roll_offset(f):
    return int(round(SPEED * (STOP - min(f, STOP))))


def japanese(name, f):
    """Every pixel of frame f that can hold Japanese lettering."""
    if name == "ENDING_B":
        off, mask, _ = roll_parts()
        o = off - roll_offset(f)
        return mask[o:o + H]
    m = np.zeros((H, W), bool)
    for b in blocks_cached(name):
        if "first" in b and b["first"] <= f <= b["last"]:
            m |= card_parts(name, b["id"])[1]
    return m


@functools.lru_cache(None)
def blocks_cached(name):
    return tuple(blocks(name))


# ---- taking it out

def spread(diff, known, sigma):
    """Known values of diff carried into the unknown: normalised blur. Also the weight found."""
    k = known.astype(np.float32)
    w = cv2.GaussianBlur(k, (0, 0), sigma)
    s = cv2.GaussianBlur(diff * (k if diff.ndim == 2 else k[..., None]), (0, 0), sigma)
    return s / np.maximum(w, 1e-4)[(...,) if diff.ndim == 2 else (..., None)], w


def align(donor, frame, known):
    """Affine warp taking the donor's pixels onto the frame's, fitted where both show the picture; None if it fails."""
    a = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY), (W // 2, H // 2)).astype(np.float32)
    b = cv2.resize(cv2.cvtColor(donor, cv2.COLOR_RGB2GRAY), (W // 2, H // 2)).astype(np.float32)
    k = cv2.resize(known.astype("u1"), (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
    try:
        _, m = cv2.findTransformECC(a, b, np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 1e-4), k, 5)
    except cv2.error:
        return None
    m[:, 2] *= 2
    return m


def clean(F, f, mask, donors, mask_of):
    """Frame f without the masked lettering: from other frames that show those pixels, moved and relit to match what is
    still visible around them; what none of them explains is inpainted."""
    frame = np.asarray(F[f])
    out = frame.copy()
    img = frame.astype(np.float32)
    best = np.where(mask, 12., 0.)          # the worst mismatch still taken; each pixel keeps its best explanation
    for g in donors:
        if best.max() < 4:
            break
        if not 0 <= g < len(F) or g == f:
            continue
        other, hidden = np.asarray(F[g]), mask_of(g)
        both = ~mask & ~hidden
        move = None
        if np.abs(img - other)[both].mean() > 2.5:
            move = align(other, frame, both)
        if move is not None:
            flags = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
            other = cv2.warpAffine(other, move, (W, H), flags=flags, borderMode=cv2.BORDER_REPLICATE)
            hidden = cv2.warpAffine(hidden.astype("u1"), move, (W, H), flags=flags | cv2.INTER_NEAREST, borderValue=1) > 0
        usable = ~hidden
        both = usable & ~mask
        light, weight = spread(img - other, both, 7)
        donor = other + light
        err, _ = spread(np.abs(img - donor).max(2), both, 5)
        ok = mask & usable & (err < best) & (weight > .04)
        out[ok] = np.clip(donor[ok], 0, 255)
        best[ok] = err[ok]
    todo = mask & (best >= 12)
    if todo.any():
        out = cv2.inpaint(out, cv2.dilate(todo.astype("u1"), np.ones((3, 3))) & mask.astype("u1"), 3, cv2.INPAINT_TELEA)
    return out


def strengths(frame, bare, parts):
    """How far each card has faded in, from its strokes and rim. The originals never show two cards at once (one fades
    out, then the next fades in), so only the card that best explains the picture gets a strength: cards in the same
    place would otherwise each claim the other's lettering."""
    now = frame.astype(np.float32) - bare
    fulls, union = [], np.zeros((H, W), bool)
    for core, _, _, hold in parts:
        ring = cv2.dilate(core.astype("u1"), np.ones((3, 3))) > 0
        full = hold.astype(np.float32) - bare
        full *= (ring & (np.abs(full).max(2) > 60))[..., None]
        fulls.append(full)
        union |= ring
    seen, found, best = now[union].ravel(), [0.] * len(parts), None
    for i, full in enumerate(fulls):
        x = full[union].ravel()
        if np.count_nonzero(x) <= 120:
            continue
        a = float(np.clip(seen @ x / (x @ x), 0, 1))
        left = float(((seen - a * x) ** 2).sum())
        if best is None or left < best[0]:
            best = left, i, a
    if best and best[2] >= .025:
        found[best[1]] = 1. if best[2] > .88 else best[2]
    return found


def cards_frame(name, F, f):
    live = [b for b in blocks_cached(name) if "first" in b and b["first"] <= f <= b["last"]]
    if not live:
        return None
    mask = japanese(name, f)
    donors = []
    for d in (3, 6, 10, 16, 24, 36):
        donors += [f - d, f + d]
    for b in live:
        donors += [b["first"] - 2, b["last"] + 2, b["first"] - 14, b["last"] + 14]
    donors.sort(key=lambda g: abs(g - f))
    donors += PLATES[name]
    mask_of = functools.lru_cache(None)(functools.partial(japanese, name))
    bare = clean(F, f, mask, donors, mask_of)
    frame = np.asarray(F[f])
    parts = [card_parts(name, b["id"]) for b in live]
    for (_, m, layer, _), a in zip(parts, strengths(frame, bare, parts)):
        if a:
            if (mask & ~m).any():           # only this card is there: take out no more than its own lettering
                bare = clean(F, f, m, donors, mask_of)
            out = frame.astype(np.float32)
            out[m] = bare[m]
            return np.clip(over(out, layer, a) + .5, 0, 255).astype("u1")
    return None


def roll_frame(F, f):
    off, _, layer = roll_parts()
    o = off - roll_offset(f)
    mask = japanese("ENDING_B", f)
    en = layer[o:o + H]
    if not mask.any() and not en[..., 3].any():
        return None
    donors = [f + s * d for d in (3, 6, 10, 15, 21, 28, 38, 52) for s in (-1, 1)]
    bare = clean(F, f, mask, donors, functools.lru_cache(None)(functools.partial(japanese, "ENDING_B")))
    return np.clip(over(bare.astype(np.float32), en) + .5, 0, 255).astype("u1")


# ---- the title

@functools.lru_cache(None)
def logo_layers():
    """(finished big line, its small lines, the white-blue flying big line) as 480x144 float RGBA."""
    done = np.asarray(gfx.logo(), np.float32).copy()
    done[..., 3] /= 255
    ramp = np.clip((np.arange(144, dtype=np.float32) - 95) / 4, 0, 1)[:, None]
    big, small = done.copy(), done.copy()
    big[..., 3] *= 1 - ramp
    small[..., 3] *= ramp
    # in flight the original's letters are solid, pale to bright blue, over a dark shadow
    ink = ((done[..., 2] - done[..., 0] > 40) & (done[..., 3] > .9) & (done[..., 1] < 190)).astype(np.float32) * (1 - ramp)
    ink = cv2.GaussianBlur(ink, (0, 0), .5)
    t = np.clip((np.arange(480) - 40) / 400, 0, 1)[None, :, None]
    rows = np.clip((np.arange(144) - 20) / 76, 0, 1)[:, None, None]
    low = np.array((235, 246, 255)) * (1 - t * .2)
    paint = (np.array((24, 120, 222)) * (1 - rows) + low * rows).astype(np.float32)
    shadow = cv2.warpAffine(ink, np.float32([[1, 0, 2.5], [0, 1, 2.5]]), (W, 144)) * .7 * (1 - ink)
    a = ink + shadow
    rgb = (paint * ink[..., None] + np.array((6, 14, 70), np.float32) * shadow[..., None]) / np.maximum(a, 1e-6)[..., None]
    return big, small, np.dstack([rgb, a]).astype(np.float32)


def placed(layer, scale=1., dx=0., dy=0.):
    """The 144-row layer on a screen-sized one, scaled about the logo's centre."""
    cx, cy = 240., 60.
    m = np.float32([[scale, 0, cx - scale * cx + dx], [0, scale, LOGO_Y + cy - scale * cy + dy]])
    premul = np.dstack([layer[..., :3] * layer[..., 3:], layer[..., 3]])
    out = cv2.warpAffine(premul, m, (W, H), flags=cv2.INTER_CUBIC if scale > 1 else cv2.INTER_LINEAR)
    a = np.clip(out[..., 3:], 0, 1)
    return np.dstack([np.clip(out[..., :3] / np.maximum(a, 1e-4), 0, 255), a])


def camera(f):
    """Frame f's coordinates -> frame PLATE's: the sky zooms out steadily until frame 890 (measured with ECC)."""
    u = min(f, 890) - PLATE
    s = 1 + .00063 * u
    return np.array([[s, 0, -.152 * u], [0, s, -.087 * u], [0, 0, 1]])


@functools.lru_cache(1)
def wide_sky():
    """The whole sky without lettering, as framed at SKY_REF: that frame, its title rows from the clean plate."""
    F = frames("OPENING")
    m = (np.linalg.inv(camera(PLATE)) @ camera(SKY_REF))[:2]
    old = cv2.warpAffine(np.asarray(F[PLATE]), m, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                         borderMode=cv2.BORDER_REFLECT_101)
    # right of x 440 PLATE runs out, and SKY_REF has only the end of one stroke there
    stroke = np.zeros((H, W), "u1")
    stroke[140:162, 440:470] = 1
    out = cv2.inpaint(np.asarray(F[SKY_REF]), stroke, 3, cv2.INPAINT_TELEA)
    fade = np.clip((448 - np.arange(W)) / 16, 0, 1)[None, :, None]          # no seam between the two
    fade[:, :440] = np.maximum(fade[:, :440], 1)
    rows = slice(*TITLE_BOX)
    out[rows] = old[rows] * fade + out[rows] * (1 - fade) + .5
    return out


def title_picture(F, f):
    """The English title over frame f's sky, for f up to the ripples."""
    m = (np.linalg.inv(camera(SKY_REF)) @ camera(f))[:2]
    plate = cv2.warpAffine(wide_sky(), m, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                           borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    big, small, flying = logo_layers()
    if f < SET:
        sky = plate
    else:
        # the rays behind the title: the light that shows above and below it, carried across the title's rows
        known = np.ones((H, W), bool)
        known[TITLE_BOX[0]:TITLE_BOX[1]] = False
        diff = F[f].astype(np.float32) - plate
        top, bottom = diff[TITLE_BOX[0] - 4:TITLE_BOX[0]].mean(0), diff[TITLE_BOX[1]:TITLE_BOX[1] + 4].mean(0)
        top, bottom = (cv2.GaussianBlur(x[None], (0, 0), 12)[0] for x in (top, bottom))
        t = np.linspace(0, 1, TITLE_BOX[1] - TITLE_BOX[0], dtype=np.float32)[:, None, None]
        sky = F[f].astype(np.float32)
        sky[TITLE_BOX[0]:TITLE_BOX[1]] = np.clip(plate[TITLE_BOX[0]:TITLE_BOX[1]] + top[None] * (1 - t) + bottom[None] * t, 0, 255)
    if f < SET:
        # like the original: enters large from the lower right, 1.5x at frame 780, settled at SET; capped at 5x so
        # that the letters still read as letters
        s = float(np.interp(f, (FLY, 722, 744, 764, 780, 796, SET), (5.5, 4.8, 3.2, 2.1, 1.5, 1.15, 1.)))
        k = (s - 1) / 4.5                     # 1 when it enters, 0 when settled
        dx, dy = 1000 * k, 250 * k            # enters from the lower right: its left end comes first
        turn = min(1., max(0., (f - 776) / 34))
        out = sky
        if turn < 1:
            out = over(out, placed(flying, s, dx, dy), 1 - turn * turn)
        if turn > 0:
            out = over(out, placed(big, s, dx, dy), turn)
        return out
    glow = float(np.interp(f, (856, 866, 880, RIPPLE), (0, .3, .85, .85)))
    out = sky
    show = float(np.interp(f, (840, 856), (0, 1)))
    both = placed(big)
    under = placed(small)
    if glow:
        a = np.maximum(both[..., 3], under[..., 3] * show)
        halo = np.clip(cv2.GaussianBlur(a, (0, 0), 7) * 2.2, 0, 1) * glow
        out = out * (1 - halo[..., None]) + np.array((225, 242, 255), np.float32) * halo[..., None]
    return over(over(out, both), under, show)


def title_frame(F, f):
    if f < FLY or f >= GONE:
        return None
    if f < RIPPLE:
        return np.clip(title_picture(F, f) + .5, 0, 255).astype("u1")
    # ripples: what shows of the tree scene stays, everything else in the title's rows is the English title
    frame = F[f].astype(np.float32)
    was, tree = F[RIPPLE - 1].astype(np.float32), F[TREE].astype(np.float32)
    off = lambda ref: cv2.blur(np.abs(frame - ref).mean(2), (3, 3))
    near_tree, near_title = off(tree), off(was)
    english = title_picture(F, RIPPLE - 1)
    ripple_light = (frame.min(2) > 225) & (was.min(2) < 190)
    from_tree = (near_tree < 28) | (near_tree < near_title * .8) | ripple_light
    band = np.zeros((H, W), bool)
    band[TITLE_BOX[0] - 4:TITLE_BOX[1] + 2] = True
    title_side = cv2.GaussianBlur((~from_tree & band).astype(np.float32), (0, 0), .7)[..., None]
    title_side *= float(np.interp(f, (1040, 1050), (1, 0)))
    return np.clip(frame * (1 - title_side) + english * title_side + .5, 0, 255).astype("u1")


# ---- subtitles of spoken lines

def subtitles(name):
    """[(first frame, end frame, english)] of gfx/subtitles.tsv."""
    out = []
    for line in SUBS.read_text("utf8").splitlines():
        if line and not line.startswith("#"):
            movie, start, end, _, _, en = line.split("\t")
            if movie == name:
                out.append((round(float(start) * FPS), round(float(end) * FPS), en))
    return out


@functools.lru_cache(None)
def subtitle_layer(text):
    """White with a dark outline and soft shadow, at most two lines, bottom-centred inside the title-safe area."""
    S = 4
    face = ImageFont.truetype(str(ROOT / "fonts" / gfx.FONTS["serif"][0]), 21 * S)    # 18 px cap to descender
    lines = [text]
    if face.getlength(text) > 420 * S or len(text) > 42:
        words = text.split()
        cut = min(range(1, len(words)), key=lambda i: max(face.getlength(" ".join(words[:i])), face.getlength(" ".join(words[i:]))))
        lines = [" ".join(words[:cut]), " ".join(words[cut:])]
    if any(face.getlength(x) > 430 * S for x in lines):
        raise ValueError(f"subtitle does not fit two lines: {text!r}")
    under, fill = Image.new("L", (W * S, H * S), 0), Image.new("L", (W * S, H * S), 0)
    for i, line in enumerate(lines):
        at = (W * S // 2, (252 - 22 * (len(lines) - 1 - i)) * S)
        ImageDraw.Draw(fill).text(at, line, 255, face, anchor="ms")
        ImageDraw.Draw(under).text(at, line, 255, face, anchor="ms", stroke_width=round(2.2 * S), stroke_fill=255)
    small = lambda im: np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
    u, f = small(under), small(fill)
    shadow = cv2.warpAffine(u, np.float32([[1, 0, 1.5], [0, 1, 1.5]]), (W, H))
    dark = np.maximum(u * .95, cv2.GaussianBlur(shadow, (0, 0), 1.5) * .7)
    a = f + dark * (1 - f)
    rgb = (255 * f[..., None] + np.array((10, 10, 24)) * (dark * (1 - f))[..., None]) / np.maximum(a, 1e-6)[..., None]
    return np.dstack([rgb, a]).astype(np.float32)


def subtitle_frame(name, F, f):
    for first, end, en in subtitles(name):
        if first <= f < end:
            return np.clip(over(F[f].astype(np.float32), subtitle_layer(en)) + .5, 0, 255).astype("u1")
    return None


def english_frame(name, F, f):
    """Frame f in English, or None where the original needs none."""
    if name not in CREDITS:
        return subtitle_frame(name, F, f)
    if name == "ENDING_B":
        return roll_frame(F, f)
    if name == "OPENING" and FLY <= f < GONE:
        return title_frame(F, f)
    return cards_frame(name, F, f)


# ---- rendering

def stamp(name):
    """Of everything the output is made from."""
    h = hashlib.sha1()
    h.update(repr(blocks(name) if name in CREDITS else subtitles(name)).encode("utf8"))
    for source in (Path(__file__), Path(pmf.__file__), ROOT / "fonts" / gfx.FONTS["serif"][0]):
        h.update(source.read_bytes().replace(b"\r\n", b"\n"))
    h.update(inspect.getsource(gfx.logo).encode("utf8"))
    h.update((DISC / f"{name}.PMF").read_bytes())
    return h.hexdigest()


def stale(name):
    out, mark = WORK / f"{name}.PMF", WORK / f"{name}.stamp"
    return not (out.exists() and mark.exists() and mark.read_text() == stamp(name)
                and out.stat().st_size == (DISC / f"{name}.PMF").stat().st_size)


def _chunk(job):
    name, lo, hi = job
    cv2.setNumThreads(1)
    F = frames(name)
    out = np.memmap(WORK / f"{name}.en.rgb", "u1", "r+").reshape(-1, H, W, 3)
    changed = []
    for f in range(lo, hi):
        new = english_frame(name, F, f)
        if new is not None:
            out[f] = new
            changed.append(f)
    out.flush()
    return changed


def sheet(path, F, G, numbers, zoom=1):
    """Original beside English, two frames to a row."""
    w, h = W * zoom, H * zoom
    im = Image.new("RGB", (4 * w + 16, -(-len(numbers) // 2) * (h + 4)), "black")
    d = ImageDraw.Draw(im)
    for i, n in enumerate(numbers):
        x, y = i % 2 * (2 * w + 12), i // 2 * (h + 4)
        for k, src in enumerate((F, G)):
            im.paste(Image.fromarray(np.asarray(src[n])).resize((w, h), Image.LANCZOS), (x + k * (w + 4), y))
        d.text((x + 2, y + 2), str(n), fill="red")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def render(name):
    F = frames(name)
    english = WORK / f"{name}.en.rgb"
    english.write_bytes(F.tobytes())
    step = 40
    with ProcessPoolExecutor(7) as pool:
        parts = pool.map(_chunk, [(name, a, min(a + step, len(F))) for a in range(0, len(F), step)])
        changed = {f for part in parts for f in part}
    G = np.memmap(english, "u1", "r").reshape(-1, H, W, 3)
    data = (DISC / f"{name}.PMF").read_bytes()
    (WORK / f"{name}.PMF").write_bytes(pmf.replace(data, G, changed))
    (WORK / f"{name}.stamp").write_text(stamp(name))
    numbers = sorted(changed)[::30]
    sheet(QA / f"{name}.png", F, G, numbers)
    print(f"{name}: {len(changed)} of {len(F)} frames redrawn")


def replacements():
    for name in NAMES:
        if stale(name):
            render(name)
    return {f"/PSP_GAME/USRDIR/DATA/MOVIE/{n}.PMF": (WORK / f"{n}.PMF").read_bytes() for n in NAMES}


def check():
    texts = [en for b in table() for *_, en in b["rows"]] + [en for n in NAMES for *_, en in subtitles(n)]
    bad = [f"not English: {en!r}" for en in texts if not en or not en.replace("©", "").isascii()]
    bad += [f"{n}: no lines" for n in NAMES if not (blocks(n) or subtitles(n))]
    bad += [f"{n}: not rendered from today's table and code" for n in NAMES if stale(n)]
    for line in bad:
        print(line)
    return 1 if bad else 0


def main():
    cmd, *args = sys.argv[1:] or ["check"]
    if cmd == "check":
        return check()
    if cmd == "render":
        for name in args or NAMES:
            render(name)
        return 0
    if cmd == "preview":
        name, *numbers = args
        numbers = [int(n) for n in numbers]
        F = frames(name)
        G = {n: english_frame(name, F, n) for n in numbers}
        G = {n: F[n] if g is None else g for n, g in G.items()}
        sheet(QA / f"{name}.preview.png", F, G, numbers)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
