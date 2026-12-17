"""2D poster statics (owner 2026-12-08: "the statics are fully AI generated and look really bad ... try not to do 3D stuff. Use 2D
stuff, put the bag and make the text and everything do the work, or put some graphics"; references from Pinterest:
docs/research/2026-12-pinterest-statics.md, pipeline/pinterest_refs.py).

The REAL packshot is cut out of its white studio backdrop (no AI anywhere) and set on a flat designed page where type, colour blocks,
callout lines, paper and stickers do the work. Layout "poster" in brand_statics (render() wraps it), one of these looks:

  bigword   one giant word behind the bag, tone on tone (SALE / GIFT / HERS ...), the bag overlapping it, a line + the % sticker
  letter    a word whose O is the bag ("M[bag]M"), a small line under it, the % pill
  callout   a serif headline, the bag large, 2-3 thin lines to its features with handwritten labels, the % sticker
  split     two-tone page, the product name huge and vertical in the dark strip, the bag across the split, 3 ticks, the % big
  bigpct    the % in giant numerals on a bold colour, the bag over it, one line
  paper     a scrapbook: the bag in a taped polaroid, a sticky note with the line in handwriting, a torn strip with the %
  poster    a printed street poster: a big bold question, the bag, one line, the % sticker

Spec keys: look, photo (a white-backdrop packshot), word (bigword / letter), headline, sub, points [{x, y, text}] (callout: x, y are
fractions of the bag's box), ticks [3 short lines] (split), pct, bg / accent / ink (RGB) or palette (name in PALETTES), brand;
bigword / poster also take sticker_r, sticker_xy [x, y] (the sticker's centre as fractions of the page: set where it clears the
bag and its strap) and bag_scale (a smaller bag box, default 1.0) (B080 QA 2026-12-17: stickers sat on the strap ring).
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import brand_statics as bs

F = lambda n, s: ImageFont.truetype(os.path.join(bs.FONTS, n), max(10, int(s * bs.SCALE[0])))  # noqa: E731
ANTON = lambda s: F("Anton.ttf", s)  # noqa: E731
BEBAS = lambda s: F("BebasNeue.ttf", s)  # noqa: E731
DIDONE = lambda s: F("DMSerifDisplay.ttf", s)  # noqa: E731
DIDONE_I = lambda s: F("DMSerifDisplay-Italic.ttf", s)  # noqa: E731
HAND = lambda s: F("Caveat.ttf", s)  # noqa: E731
MARKER = lambda s: F("PermanentMarker.ttf", s)  # noqa: E731


def SANS(s, w="SemiBold"):
    f = F("Inter.ttf", s)
    try:
        f.set_variation_by_name(w)
    except Exception:
        pass
    return f


PALETTES = {    # bg, accent, ink: flat 2D colour, never a rendered scene
    "pine": ((22, 64, 46), (214, 176, 98), (250, 244, 232)),
    "cranberry": ((148, 20, 36), (250, 226, 190), (255, 250, 242)),
    "cream": ((245, 238, 226), (176, 24, 40), (36, 26, 20)),
    "blush": ((240, 214, 208), (150, 24, 44), (52, 28, 26)),
    "butter": ((250, 222, 92), (24, 20, 18), (24, 20, 18)),
    "cocoa": ((92, 58, 40), (242, 214, 170), (250, 240, 226)),
    "sage": ((206, 214, 190), (60, 78, 52), (36, 40, 30)),
    "snow": ((236, 238, 240), (176, 24, 40), (26, 30, 36)),
    "red": ((206, 26, 38), (255, 240, 214), (255, 250, 244)),
}


def colours(a, default):
    bg, acc, ink = PALETTES[a.get("palette") or default]
    return (tuple(a.get("bg") or bg), tuple(a.get("accent") or acc), tuple(a.get("ink") or ink))


def cutout(im):
    """The bag out of its white studio backdrop as RGBA, trimmed: every near-white region that touches the edge (backdrop, floor
    shadow) and every large enclosed near-white hole (inside the strap loop) becomes transparent; the edge is softened by a pixel."""
    import cv2
    im = bs.whiten(im.convert("RGB"))
    a = np.asarray(im, dtype=np.int16)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    chroma = a.max(axis=2) - a.min(axis=2)
    # GrabCut seeded from the studio backdrop: the pure white touching the edge is surely backdrop, the light colourless floor and
    # contact shadow around it probably backdrop, dark or coloured pixels surely bag; then every enclosed pure-white pocket (inside the
    # strap loop, the gaps between strap and body) is backdrop too (QA 2026-12-08 on B062r2: white floor slivers on dark pages)
    H, W = lum.shape
    white = ((lum > 232) & (chroma < 16)).astype(np.uint8)
    light = ((lum > 178) & (chroma < 24)).astype(np.uint8)
    edge_of = lambda m: (lambda n_lab: np.isin(n_lab[1], [i for i in range(1, n_lab[0]) if  # noqa: E731
                         n_lab[2][i][0] == 0 or n_lab[2][i][1] == 0 or n_lab[2][i][0] + n_lab[2][i][2] >= W or
                         n_lab[2][i][1] + n_lab[2][i][3] >= H]))(cv2.connectedComponentsWithStats(m, connectivity=4)[:3])
    sure_bg, prob_bg = edge_of(white), edge_of(light)
    gc = np.full((H, W), cv2.GC_PR_FGD, np.uint8)
    gc[prob_bg] = cv2.GC_PR_BGD
    gc[sure_bg] = cv2.GC_BGD
    gc[(lum < 150) | (chroma > 40)] = cv2.GC_FGD
    k = min(1.0, 900 / max(H, W))
    small = cv2.resize(np.asarray(im)[:, :, ::-1].copy(), (int(W * k), int(H * k)), interpolation=cv2.INTER_AREA)
    gcs = cv2.resize(gc, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
    try:
        cv2.grabCut(small, gcs, None, np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64), 4, cv2.GC_INIT_WITH_MASK)
        fg = cv2.resize(((gcs == cv2.GC_FGD) | (gcs == cv2.GC_PR_FGD)).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR) > 0
    except cv2.error:
        fg = ~prob_bg
    fg &= ~sure_bg
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, connectivity=4)
    for i in range(1, n):
        if st[i][4] > max(120, 0.00004 * W * H):
            fg &= lab != i
    body = float(np.median(lum[fg])) if fg.any() else 120.0   # (relative to the bag: a black bag's floor is a darker grey)
    lightish = (lum > max(150.0, min(165.0, body + 45))) & (chroma < 26)   # peel the grey floor left in the gaps under the bag: light colourless pixels
    for _ in range(4):                              # that touch the backdrop go with it, a few pixels at a time
        near = cv2.dilate((~fg).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        peel = fg & near & lightish
        if not peel.any():
            break
        fg &= ~peel
    n, lab, st, _ = cv2.connectedComponentsWithStats((~fg).astype(np.uint8), connectivity=4)   # holes inside the bag stay see-through
    for i in range(1, n):                           # only where the backdrop really shows (a gap between strap and body is white);
        x, y, w, h, area = st[i]                    # a hole on the leather (GrabCut or the peel misjudged a highlight) is filled back
        if x == 0 or y == 0 or x + w >= W or y + h >= H:
            continue
        if float(np.mean(lum[lab == i])) < 215:
            fg |= lab == i
    bg = ~fg
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    alpha = cv2.erode(alpha, np.ones((2, 2), np.uint8))
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.8)
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(alpha))
    box = out.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    if not box:
        raise ValueError("poster: nothing left of the packshot after the cut-out (not a white studio packshot?)")
    return out.crop(box)


def fit_h(bag, w, h):
    s = min(w / bag.width, h / bag.height)
    return bag.resize((max(1, int(bag.width * s)), max(1, int(bag.height * s))), Image.LANCZOS)


def shadow(c, box, strength=0.35, spread=0.10):
    """A soft contact shadow on the floor under a placed bag (flat page: kept low and subtle)."""
    x0, y0, x1, y1 = box
    sh = Image.new("L", c.size, 0)
    ImageDraw.Draw(sh).ellipse([x0 + spread * (x1 - x0), y1 - 18, x1 - spread * (x1 - x0), y1 + 16], fill=int(255 * strength))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    dark = Image.new("RGBA", c.size, (0, 0, 0, 0))
    dark.putalpha(sh)
    c.alpha_composite(dark)


def place(c, bag, cx, bottom, w, h, drop=True):
    b = fit_h(bag, w, h)
    x, y = int(cx - b.width / 2), int(bottom - b.height)
    if drop:
        shadow(c, (x, y, x + b.width, y + b.height))
    c.alpha_composite(b, (x, y))
    if bs.TRACK[0]:
        m = b.getchannel("A").point(lambda v: 255 if v > 60 else 0)
        bs.note("photo", (x, y, x + b.width, y + b.height), mask=m)
    return (x, y, x + b.width, y + b.height)


def tw(d, t, f):
    return d.textlength(t, font=f)


def fit_one(d, t, maker, size, max_w, lo=24):
    while size > lo and tw(d, t, maker(size)) > max_w:
        size -= 2
    return maker(size)


def lines_of(d, text, f, max_w):
    """The words in as few lines of max_w as fit, then the breaks moved so the lines balance and, where it fits, fall at the end
    of a sentence (B068 S07 2026-12-15: a greedy wrap left 'her.' alone on the last line)."""
    words = text.split()
    out, cur = [], ""
    for wd in words:
        nxt = (cur + " " + wd).strip()
        if cur and tw(d, nxt, f) > max_w:
            out.append(cur)
            cur = wd
        else:
            cur = nxt
    greedy = out + ([cur] if cur else [])
    n = len(greedy)
    if n < 2 or len(words) > 18:
        return greedy
    import itertools
    best = None
    for cuts in itertools.combinations(range(1, len(words)), n - 1):
        ls = [" ".join(words[a:b]) for a, b in zip((0,) + cuts, cuts + (len(words),))]
        ws = [tw(d, ln, f) for ln in ls]
        if max(ws) > max_w:
            continue
        cost = (max(ws) - min(ws)) - sum(0.35 * max_w for c in cuts if words[c - 1][-1] in ".?!:;")
        if best is None or cost < best[0]:
            best = (cost, ls)
    return best[1] if best else greedy


def lone_word(ls):
    """A line that is one short word inside a longer text ('Just' alone on B071 S10's sticky note, 2026-12-15)."""
    return len(" ".join(ls).split()) > 3 and any(len(ln.split()) == 1 and len(ln.strip(".,?!:;")) <= 5 for ln in ls)


def block(d, text, maker, size, max_w, max_lines=3, lo=26):
    """The largest font (from size down) that sets text in at most max_lines lines of max_w; a set with one short word alone on
    a line tries up to 20% smaller for one without."""
    while size > lo:
        f = maker(size)
        ls = lines_of(d, text, f, max_w)
        if len(ls) <= max_lines and all(tw(d, ln, f) <= max_w for ln in ls):
            if lone_word(ls):
                s2 = size - 2
                while s2 >= max(lo, int(size * 0.8)):
                    f2 = maker(s2)
                    l2 = lines_of(d, text, f2, max_w)
                    if len(l2) <= max_lines and all(tw(d, ln, f2) <= max_w for ln in l2) and not lone_word(l2):
                        return f2, l2
                    s2 -= 2
            return f, ls
        size -= 2
    f = maker(lo)
    return f, lines_of(d, text, f, max_w)


def draw_lines(d, ls, f, fill, x, y, align="left", lh=1.08, W=None, kind="text"):
    asc, desc = f.getmetrics()
    step = int((asc + desc) * lh)
    for ln in ls:
        w = tw(d, ln, f)
        xx = x if align == "left" else (x - w if align == "right" else x - w / 2)
        d.text((xx, y), ln, font=f, fill=fill)
        if bs.TRACK[0]:
            bb = d.textbbox((xx, y), ln, font=f)
            bs.note(kind, bb, label=ln)
        y += step
    return y


def offer(a):
    return bs.offer_text(a) or ""


def sticker(c, cx, cy, r, text, fill, ink, angle=-10, scallop=True):
    """A round sale sticker (a flat 2D burst), its words in Anton: '50%' over 'OFF'."""
    S = 4
    big = Image.new("RGBA", (int(2.4 * r * S), int(2.4 * r * S)), (0, 0, 0, 0))
    g = ImageDraw.Draw(big)
    o = big.width / 2
    if scallop:
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            rr = r * S * (1.0 if i % 2 == 0 else 0.92)
            pts.append((o + rr * math.cos(t), o + rr * math.sin(t)))
        g.polygon(pts, fill=fill)
    else:
        g.ellipse([o - r * S, o - r * S, o + r * S, o + r * S], fill=fill)
    g.ellipse([o - 0.82 * r * S, o - 0.82 * r * S, o + 0.82 * r * S, o + 0.82 * r * S], outline=ink, width=int(0.025 * r * S))
    parts = text.split()
    top = " ".join(p for p in parts if "%" in p) or parts[0]
    rest = " ".join(p for p in parts if p not in top.split()) or ""
    fa = ImageFont.truetype(os.path.join(bs.FONTS, "Anton.ttf"), int(0.62 * r * S))
    while g.textlength(top, font=fa) > 1.30 * r * S:
        fa = ImageFont.truetype(os.path.join(bs.FONTS, "Anton.ttf"), int(fa.size * 0.92))
    fb = ImageFont.truetype(os.path.join(bs.FONTS, "Anton.ttf"), int(0.30 * r * S))
    h1 = fa.getbbox(top)[3] - fa.getbbox(top)[1]
    h2 = (fb.getbbox(rest)[3] - fb.getbbox(rest)[1]) if rest else 0
    y = o - (h1 + (0.10 * r * S if rest else 0) + h2) / 2
    g.text((o - g.textlength(top, font=fa) / 2, y - fa.getbbox(top)[1]), top, font=fa, fill=ink)
    if rest:
        y2 = y + h1 + 0.10 * r * S
        g.text((o - g.textlength(rest, font=fb) / 2, y2 - fb.getbbox(rest)[1]), rest, font=fb, fill=ink)
    big = big.rotate(angle, resample=Image.BICUBIC).resize((int(2.4 * r), int(2.4 * r)), Image.LANCZOS)
    c.alpha_composite(big, (int(cx - 1.2 * r), int(cy - 1.2 * r)))
    if bs.TRACK[0]:
        bs.note("badge", (cx - r, cy - r, cx + r, cy + r), label=text)


def pill(c, d, cx, y, text, bg, fg, size=40):
    f = ANTON(size)
    w = tw(d, text, f) + 1.4 * size
    h = 1.55 * size
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + h], radius=h / 2, fill=bg)
    asc = f.getbbox(text)
    d.text((cx - tw(d, text, f) / 2, y + (h - (asc[3] - asc[1])) / 2 - asc[1]), text, font=f, fill=fg)
    if bs.TRACK[0]:
        bs.note("pill", (cx - w / 2, y, cx + w / 2, y + h), label=text)
    return y + h


def brand(d, W, y, ink, x=None, align="center"):
    f = SANS(24, "SemiBold")
    t = " ".join("LIBRA CASES")
    xx = (W - tw(d, t, f)) / 2 if align == "center" else x
    d.text((xx, y), t, font=f, fill=ink)
    return y + 30


def page(W, H, bg, grain=4):
    """A flat page with a whisper of print grain (so it reads printed, not rendered)."""
    rng = np.random.default_rng(7)
    arr = np.ones((H, W, 3)) * np.array(bg, dtype=float)
    arr += rng.normal(0, grain, (H, W, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB").convert("RGBA")


def tone(c, k):
    """bg colour a step darker (k < 0) or lighter (k > 0)."""
    return tuple(int(max(0, min(255, v + (255 - v) * k if k > 0 else v * (1 + k)))) for v in c)


# ---------------------------------------------------------------- the looks

def bigword(a, bag, W, H):
    bg, acc, ink = colours(a, "cranberry")
    c = page(W, H, bg)
    d = ImageDraw.Draw(c)
    brand(d, W, 52, ink)
    word = (a.get("word") or "GIFT").upper()
    size = 600
    f = ANTON(size)
    while tw(d, word, f) > W - 70 and size > 120:
        size -= 8
        f = ANTON(size)
    bb = d.textbbox((0, 0), word, font=f)
    y0 = 110
    col = tuple(a.get("word_colour") or tone(bg, 0.16 if sum(bg) < 380 else -0.10))
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y0 - bb[1]), word, font=f, fill=col)
    word_bottom = y0 + bb[3] - bb[1]
    fh, ls = block(d, a.get("headline", ""), DIDONE, 62, W - 160, 2)
    hh = len(ls) * int(sum(fh.getmetrics()) * 1.08)
    f2, l2 = block(d, a.get("sub", ""), SANS, 40, W - 220, 2) if a.get("sub") else (None, [])   # (B071 QA: 30 read as 9 pt on a phone)
    sh_ = len(l2) * int(sum(f2.getmetrics()) * 1.2) + 14 if l2 else 0
    bottom = H - 80 - hh - sh_ - 40
    top = y0 + 0.40 * (word_bottom - y0)
    k_ = float(a.get("bag_scale") or 1.0)           # (B080 QA 2026-12-17: a smaller bag leaves room for the sticker off its strap)
    box = place(c, bag, W / 2, bottom, (W - 220) * k_, (bottom - top) * k_)
    y = draw_lines(d, ls, fh, ink, W / 2, H - 80 - hh - sh_, align="center")
    if l2:                                          # (QA 2026-12-08: the sub was dropped)
        draw_lines(d, l2, f2, tone(ink, -0.15) if sum(ink) > 380 else tone(ink, 0.3), W / 2, y + 14, align="center", lh=1.2)
    if offer(a):                                    # (beside the strap at the bag's upper corner: never on its handle rings)
        r_ = int(a.get("sticker_r", 106))           # (B075 QA 2026-12-15: 106 was the batch's smallest offer)
        sx_, sy_ = ((a["sticker_xy"][0] * W, a["sticker_xy"][1] * H) if a.get("sticker_xy") else   # (B080 QA: never over the bag)
                    (min(box[2] + 10, W - 24 - r_), box[1] + 0.12 * (box[3] - box[1])))
        sticker(c, sx_, sy_, r_, offer(a), acc, bg, angle=-12)
    return c


def letter(a, bag, W, H):
    bg, acc, ink = colours(a, "cream")
    c = page(W, H, bg)
    d = ImageDraw.Draw(c)
    brand(d, W, 52, ink)
    word = (a.get("word") or "MOM").upper()
    if "O" not in word:
        raise ValueError("poster letter: the word needs an O for the bag to stand in")
    i = word.index("O")
    L, R = word[:i], word[i + 1:]
    size = 330
    while True:
        f = ANTON(size)
        cap = f.getbbox("M")[3] - f.getbbox("M")[1]
        bw = fit_h(bag, 10_000, cap * 1.55).width
        total = tw(d, L, f) + tw(d, R, f) + bw + 2 * 0.06 * size
        if total <= W - 110 or size < 120:
            break
        size -= 8
    cy = H * 0.47
    base = cy + cap / 2
    x = (W - total) / 2
    d.text((x, base - f.getbbox("M")[3]), L, font=f, fill=ink)
    x += tw(d, L, f) + 0.06 * size
    b = fit_h(bag, 10_000, cap * 1.55)
    c.alpha_composite(b, (int(x), int(base - b.height + 0.04 * cap)))
    if bs.TRACK[0]:
        bs.note("photo", (x, base - b.height, x + b.width, base), mask=b.getchannel("A").point(lambda v: 255 if v > 60 else 0))
    x += b.width + 0.06 * size
    d.text((x, base - f.getbbox("M")[3]), R, font=f, fill=ink)
    fs, ls = block(d, a.get("headline", ""), DIDONE_I, 58, W - 200, 2)
    y = draw_lines(d, ls, fs, ink, W / 2, base + 70, align="center")
    if a.get("sub"):
        f2, l2 = block(d, a["sub"], SANS, 40, W - 240, 2)    # (B073 QA 2026-12-15: 30 read as 9 pt on a phone)
        y = draw_lines(d, l2, f2, tone(ink, 0.35), W / 2, y + 18, align="center")
    if offer(a):
        ps_ = int(a.get("pill_size") or 46)   # (QA 2026-12-08 B067 S08: a larger offer pill where the page is mostly empty)
        pill(c, d, W / 2, H - 170 - 1.55 * (ps_ - 46), offer(a), acc, bg, ps_)  # page colour on the accent pill: contrast on light and dark pages (B060r3)
    return c


def callout(a, bag, W, H):
    bg, acc, ink = colours(a, "blush")
    c = page(W, H, bg)
    d = ImageDraw.Draw(c)
    brand(d, W, 52, ink, x=70, align="left")
    fh, ls = block(d, a.get("headline", ""), DIDONE, 92, W - 160, 2)
    y = draw_lines(d, ls, fh, ink, 70, 120, lh=1.02)
    if a.get("sub"):
        f2, l2 = block(d, a["sub"], DIDONE_I, 46, W - 200, 1)
        y = draw_lines(d, l2, f2, acc, 72, y + 4)
    margin = int(a.get("margin", 250))         # the labels live in the side margins, never on the bag (smaller: a bigger bag)
    bw_, bh_ = W - 2 * margin - 20, H - 150 - (y + 70)
    gap = bh_ - fit_h(bag, bw_, bh_).height    # (B073 QA 2026-12-15: a wide bag is width-bound and sat on the floor under a
    box = place(c, bag, W / 2, H - 150 - 0.45 * max(0, gap), bw_, bh_)   # third of empty page: it now sits in the middle of its band)
    fl = HAND(50)
    lh = int(sum(fl.getmetrics()) * 0.92)
    used = {True: [], False: []}
    for p in (a.get("points") or [])[:3]:
        px = box[0] + p["x"] * (box[2] - box[0])
        py = box[1] + p["y"] * (box[3] - box[1])
        left = p.get("side", "left" if p["x"] < 0.5 else "right") == "left"
        ls2 = lines_of(d, p["text"], fl, margin - 50)
        hgt = lh * len(ls2)
        ty = min(max(py - hgt / 2, y + 40), H - 170 - hgt)
        for (u0, u1) in sorted(used[left]):
            if ty < u1 + 20 and ty + hgt > u0 - 20:
                ty = u1 + 24
        used[left].append((ty, ty + hgt))
        tx = 36 if left else W - 36
        wmax = max(tw(d, x, fl) for x in ls2)
        ax = tx + wmax + 12 if left else tx - wmax - 12
        d.line([(ax, ty + hgt / 2), (px, py)], fill=ink, width=3)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=acc, outline=bg, width=3)
        draw_lines(d, ls2, fl, ink, tx, ty, align="left" if left else "right", lh=0.92, kind="label")
    if offer(a):
        pill(c, d, W / 2, H - 120, offer(a), acc, bg, int(a.get("pill_size", 44)))
    return c


def split(a, bag, W, H):
    bg, acc, ink = colours(a, "cream")
    dark = tuple(a.get("strip") or (acc if sum(acc) < 400 else (58, 40, 28)))
    c = page(W, H, bg)
    d = ImageDraw.Draw(c)
    sx = int(W * 0.64)
    d.rectangle([sx, 0, W, H], fill=dark)
    name = (a.get("word") or "HOBO BAG").upper()
    d = ImageDraw.Draw(c)
    brand(d, W, 52, ink, x=60, align="left")
    fh, ls = block(d, a.get("headline", "").upper(), ANTON, int(a.get("hsize", 96)), sx - 110, 3)   # (hsize: room for the bag)
    y = draw_lines(d, ls, fh, ink, 60, 110, lh=1.0)
    fs, l2 = block(d, a.get("sub", ""), DIDONE_I, 40, sx - 120, 2)
    y = draw_lines(d, l2, fs, tone(ink, 0.3), 62, y + 10)
    ft = SANS(30, "SemiBold")
    ty = y + 40
    for t in (a.get("ticks") or [])[:3]:
        d.ellipse([60, ty, 96, ty + 36], fill=dark)
        d.line([(69, ty + 19), (76, ty + 26), (88, ty + 11)], fill=bg, width=4)
        tl = lines_of(d, t, ft, sx * 0.48)
        draw_lines(d, tl[:2], ft, ink, 112, ty - 1, lh=1.15)
        ty += 36 + 26 * max(1, len(tl[:2]))
    btop = max(ty + 10, H * 0.42)                   # (QA 2026-12-08: the bag hid half the vertical name: the name stands above it)
    bw_, bh_ = fit_h(bag, W * 0.72, H - 120 - btop).size
    fv = BEBAS(min(400, int((W - sx) * 1.15)))
    while tw(d, name, fv) > (H - 120 - bh_) - 70 and fv.size > 60:
        fv = BEBAS(int(fv.size * 0.94))
    bb = fv.getbbox(name)
    txt = Image.new("RGBA", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(txt).text((2 - bb[0], 2 - bb[1]), name, font=fv, fill=tone(dark, 0.18) + (255,))
    txt = txt.rotate(90, expand=True)
    c.alpha_composite(txt, (sx + (W - sx - txt.width) // 2, 40))
    d = ImageDraw.Draw(c)
    bcx = min(sx + 10, W - 34 - fit_h(bag, W * 0.72, H - 120 - btop).width / 2)   # (B073 QA 2026-12-15: a wide bag ran off the right edge)
    box = place(c, bag, bcx, H - 120, W * 0.72, H - 120 - btop)
    if offer(a):
        o = offer(a)
        fo = ANTON(150)
        top = o.split()[0]
        d = ImageDraw.Draw(c)
        band = box[1] - ty - 40          # (B073 QA 2026-12-15: a wide bag left the offer small beside it and a band of empty page
        if band > 200:                   # above it: the offer then fills that band, big)
            fo = ANTON(300)
            while (tw(d, top, fo) > sx - 140 or fo.size * 0.95 + 70 > band - 30) and fo.size > 70:
                fo = ANTON(int(fo.size * 0.94))
        else:
            while tw(d, top, fo) > box[0] - 70 and fo.size > 70:
                fo = ANTON(int(fo.size * 0.93))
        bb = d.textbbox((0, 0), top, font=fo)
        yb = H - 120 - (bb[3] - bb[1]) - 60
        if band > 200:
            yb = ty + (band - (bb[3] - bb[1]) - 64) / 2 + 10
        d.text((60 - bb[0], yb - bb[1]), top, font=fo, fill=acc)
        rest = " ".join(o.split()[1:])
        if rest:
            d.text((64, yb + bb[3] - bb[1] + 12), rest, font=ANTON(52), fill=ink)
    return c


def bigpct(a, bag, W, H):
    bg, acc, ink = colours(a, "butter")
    c = page(W, H, bg)
    d = ImageDraw.Draw(c)
    brand(d, W, 52, ink)
    o = offer(a) or "SALE"
    top = o.split()[0]
    f = ANTON(560)
    while tw(d, top, f) > W - 80:
        f = ANTON(int(f.size * 0.95))
    bb = d.textbbox((0, 0), top, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 100 - bb[1]), top, font=f, fill=acc)
    nb = 100 + bb[3] - bb[1]
    rest = " ".join(o.split()[1:])
    if rest:
        fr = ANTON(84)
        d.text((W - 70 - tw(d, rest, fr), nb + 6), rest, font=fr, fill=acc)
    fh, ls = block(d, a.get("headline", ""), DIDONE, 58, W - 180, 2)
    hh = len(ls) * int(sum(fh.getmetrics()) * 1.08)
    bottom = H - 80 - hh - 36
    place(c, bag, W * 0.42, bottom, W * 0.66, bottom - (100 + 0.55 * (nb - 100)))
    draw_lines(d, ls, fh, ink, W / 2, H - 80 - hh, align="center")
    return c


def paper(a, bag, W, H):
    bg, acc, ink = colours(a, "snow")
    c = page(W, H, bg, grain=7)
    d = ImageDraw.Draw(c)
    rnd = random.Random(a.get("name", "x"))
    # the polaroid (B071 QA 2026-12-15: at 56% of the width the set filled 12% of the page and the top right stood empty: now 72%,
    # the bag filling its photo; 66% leaves the right edge for the note, clear of the bag)
    pw, ph = int(W * 0.64), int(W * 0.76)
    pol = Image.new("RGBA", (pw, ph), (252, 251, 248, 255))
    inner = Image.new("RGBA", (pw - 60, pw - 60), tuple(a.get("photo_bg") or tone(acc, 0.82)) + (255,))
    b = fit_h(bag, inner.width - 36, inner.height - 36)
    inner.alpha_composite(b, ((inner.width - b.width) // 2, (inner.height - b.height) // 2 + 6))
    pol.alpha_composite(inner, (30, 30))
    bm = Image.new("L", (pw, ph), 0)                # where the bag sits, rotated with the polaroid (the note must not cover it)
    bm.paste(b.getchannel("A"), (30 + (inner.width - b.width) // 2, 30 + (inner.height - b.height) // 2 + 6))
    pol = pol.rotate(-4, expand=True, resample=Image.BICUBIC)
    bm = bm.rotate(-4, expand=True)
    sh = Image.new("RGBA", pol.size, (0, 0, 0, 0))
    sh.putalpha(pol.getchannel("A").point(lambda v: 70 if v else 0).filter(ImageFilter.GaussianBlur(14)))
    px, py = 34, 140
    c.alpha_composite(sh, (px + 14, py + 18))
    c.alpha_composite(pol, (px, py))
    # (the polaroid is not noted as the photo: the sticky note sits on its corner on purpose, like a pinned scrapbook)
    d = ImageDraw.Draw(c)
    for (tx, ty, ang) in ((px + pol.width * 0.5, py + 6, 6),):    # washi tape
        tape = Image.new("RGBA", (190, 54), tuple(tone(acc, 0.55)) + (200,))
        tape = tape.rotate(ang, expand=True)
        c.alpha_composite(tape, (int(tx - tape.width / 2), int(ty - tape.height / 2)))
    # the sticky note with the line in handwriting
    nw = int(W * 0.31)
    note_ = Image.new("RGBA", (nw, nw), (255, 236, 140, 255))
    nd = ImageDraw.Draw(note_)
    # (B071 S10 2026-12-15: the words must fit the note's height too, and a short question keeps its own line: 'Coffee run?')
    text_ = a.get("headline", "")
    ends = [i for i, wd in enumerate(text_.split()[:-1]) if wd[-1] in ".?!"]
    pick = None
    for sz in range(78, 38, -2):
        f_ = HAND(sz)
        l_ = lines_of(nd, text_, f_, nw - 56)
        lh_ = int(sum(f_.getmetrics()) * 0.95)
        if len(l_) > 4 or any(tw(nd, ln, f_) > nw - 56 for ln in l_) or lh_ * len(l_) > nw - 60:
            continue
        cut_ok = not ends or any(ln.split()[-1][-1] in ".?!" for ln in l_[:-1])
        if pick is None:
            pick = (f_, l_)
        if cut_ok and not lone_word(l_):
            pick = (f_, l_)
            break
    fh, ls = pick or block(nd, text_, HAND, 78, nw - 56, 4, 36)
    lh = int(sum(fh.getmetrics()) * 0.95)
    yy = (nw - lh * len(ls)) / 2
    for ln in ls:
        nd.text(((nw - nd.textlength(ln, font=fh)) / 2, yy), ln, font=fh, fill=(40, 34, 30))
        yy += lh
    note_ = note_.rotate(5, expand=True, resample=Image.BICUBIC)
    # (QA 2026-12-08: beside the polaroid, never over the bag; B071 2026-12-15: with the bigger polaroid the note is set where it
    # covers none of the bag, on the page, pinned over the polaroid's lower right corner and above the offer strip)
    page_bag = np.zeros((H, W), bool)
    mb = np.asarray(bm) > 60
    hh_, ww_ = min(mb.shape[0], H - py), min(mb.shape[1], W - px)
    page_bag[py:py + hh_, px:px + ww_] = mb[:hh_, :ww_]
    import cv2
    page_bag = cv2.dilate(page_bag.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0   # a margin around the bag
    na = np.asarray(note_.getchannel("A")) > 0
    strip_top = H - int(int(H * 0.15) + 0.035 * (W + 40)) - 60 if offer(a) else H - 40   # (the strip is drawn after the note)
    target = py + pol.height - int(note_.height * 0.62)
    best = None
    for nx_ in (W - note_.width - 18, W - note_.width - 40, W - note_.width - 64):
        for ny_ in range(int(py + pol.height * 0.35), int(strip_top - note_.height - 6), 8):
            hh2, ww2 = min(na.shape[0], H - ny_), min(na.shape[1], W - nx_)
            cover = int((page_bag[ny_:ny_ + hh2, nx_:nx_ + ww2] & na[:hh2, :ww2]).sum())
            key = (cover > 0, cover, abs(ny_ - target) + (nx_ - (W - note_.width - 18)))
            if best is None or key < best[0]:
                best = (key, nx_, ny_)
    nx, ny = (best[1], best[2]) if best else (W - note_.width - 30, target)
    sh2 = Image.new("RGBA", note_.size, (0, 0, 0, 0))
    sh2.putalpha(note_.getchannel("A").point(lambda v: 60 if v else 0).filter(ImageFilter.GaussianBlur(12)))
    c.alpha_composite(sh2, (nx + 10, ny + 14))
    c.alpha_composite(note_, (nx, ny))
    if bs.TRACK[0]:
        bs.note("label", (nx, ny, nx + note_.width, ny + note_.height), label=a.get("headline", ""))
    # the torn strip with the offer
    if offer(a):
        sh_ = int(H * 0.15)
        strip = Image.new("RGBA", (W + 40, sh_), acc + (255,))
        m = Image.new("L", strip.size, 255)
        md = ImageDraw.Draw(m)
        pts_t = [(x, rnd.randint(0, 14)) for x in range(0, W + 41, 18)]
        pts_b = [(x, sh_ - rnd.randint(0, 14)) for x in range(W + 40, -1, -18)]
        md.polygon([(0, 20)] + pts_t + [(W + 40, 20)], fill=0)
        md.polygon(pts_b, fill=255)
        md.polygon([(0, sh_)] + [(x, y) for x, y in pts_b[::-1]] + [(W + 40, sh_)], fill=0)
        strip.putalpha(m)
        strip = strip.rotate(-2, expand=True, resample=Image.BICUBIC)
        sy = H - strip.height - 60
        c.alpha_composite(strip, (-20, sy))
        d = ImageDraw.Draw(c)
        fo = ANTON(int(sh_ * 0.62))
        o = offer(a)
        bb = d.textbbox((0, 0), o, font=fo)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], sy + (strip.height - (bb[3] - bb[1])) / 2 - bb[1]), o, font=fo, fill=bg)
    brand(d, W, 70, ink)
    return c


def poster(a, bag, W, H):
    bg, acc, ink = colours(a, "snow")
    c = page(W, H, bg, grain=6)
    d = ImageDraw.Draw(c)
    # (B068 QA 2026-12-15: the bag filled 37% of the page and the sticker was the batch's smallest offer: Julian wants the bag big
    # and the offer big; a slightly smaller headline and tighter gaps give the bag the page)
    fh, ls = block(d, (a.get("headline") or "").upper(), ANTON, 132, W - 120, 2, 60)
    y = draw_lines(d, ls, fh, ink, W / 2, 70, align="center", lh=0.98)
    sub = (a.get("sub") or "").upper()
    f2 = fit_one(d, sub, ANTON, 84, W - 160) if sub else None
    bottom = H - 105 - (f2.size * 1.2 if f2 else 0) - 14
    k_ = float(a.get("bag_scale") or 1.0)           # (B080 QA 2026-12-17: a smaller bag leaves room for the sticker off its strap)
    gap = (bottom - y - 12) - fit_h(bag, (W - 220) * k_, (bottom - y - 12) * k_).height   # (B073 QA 2026-12-15: a wide bag under a one-line
    box = place(c, bag, W / 2, bottom - 0.5 * max(0, gap), (W - 220) * k_, (bottom - y - 12) * k_)  # headline left a third of the page empty above it)
    if f2:
        xy = ((W - tw(d, sub, f2)) / 2, H - 105 - f2.size * 1.05)
        d.text(xy, sub, font=f2, fill=ink)
        if bs.TRACK[0]:
            bs.note("text", d.textbbox(xy, sub, font=f2), label=sub)
    if offer(a):
        r_ = int(a.get("sticker_r", 128))
        cx, cy = ((a["sticker_xy"][0] * W, a["sticker_xy"][1] * H) if a.get("sticker_xy") else   # (B080 QA: never over the bag)
                  clear_spot(bag, box, r_, W, top=y + 4, bottom=H - 105 - (f2.size * 1.2 if f2 else 0)))
        sticker(c, cx, cy, r_, offer(a), acc, (255, 255, 255) if sum(acc) < 450 else bg, angle=12)   # (B070: white on a cream accent was unreadable)
    brand(d, W, H - 64, ink)
    return c


def clear_spot(bag, box, r, W, top, bottom):
    """Where a sticker of radius r covers the least of the placed bag: beside its top right corner (the default), its top left,
    or a little higher or lower (B071 S12 2026-12-15: the top right corner sat on the hobo's handle and D-ring)."""
    x0, y0, x1, y1 = box
    m = np.asarray(fit_h(bag, x1 - x0, y1 - y0).getchannel("A")) > 60
    h = y1 - y0
    lo_x, hi_x = r + 12, W - r - 12
    cands = []
    for fy in (0.2, 0.05, 0.35, 0.5):
        cands.append((min(x1 + 10, W - 135), y0 + fy * h))
        cands.append((max(x0 - 10, 135), y0 + fy * h))
    best = None
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    for i, (cx, cy) in enumerate(cands):
        cx = min(max(cx, lo_x), hi_x)
        cy = min(max(cy, top + r), bottom - r)
        inside = ((xx + x0 - cx) ** 2 + (yy + y0 - cy) ** 2) <= (0.92 * r) ** 2
        cover = int((inside & m).sum())
        key = (cover > 0.02 * math.pi * r * r, cover, i)
        if best is None or key < best[0]:
            best = (key, (cx, cy))
    return best[1]


LOOKS = {"bigword": bigword, "letter": letter, "callout": callout, "split": split, "bigpct": bigpct, "paper": paper, "poster": poster}


def render(a, sd):
    W, H = a.get("size", [1080, 1350])
    look = a.get("look") or "bigword"
    if look not in LOOKS:
        raise ValueError(f"poster: unknown look {look!r} (one of {', '.join(LOOKS)})")
    im = bs.load(sd, a["photo"])
    if getattr(im, "_card", False) or not bs.studio_white(im) or bs.collage(im):
        raise ValueError("poster: needs a packshot on a white studio backdrop (one bag, not a collage)")
    return LOOKS[look](a, cutout(im), W, H)
