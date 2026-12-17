#!/usr/bin/env python3
"""Brand-styled Facebook statics (1080x1350 / 1080x1080) built from real product photos.

White-background packshots are composited with a multiply blend, so the studio white turns into the
card colour and the natural contact shadow is kept (no background removal needed).

  python3 pipeline/brand_statics.py spec.json --outdir out/ [--only NAME] [--strict]

spec.json: {"ads": [{"name": "...", "layout": "<layout>", "size": [1080, 1350], ...layout fields...}]}

Layouts
  hero      photo, headline, sub, cta, badge?, hsize?, bg?          clean product hero
  promo     photo, headline, sub, features[3], badge, cta            espresso frame + cream panel (Ads Library style)
  callouts  photo, headline, points[{text, x, y, tx, ty}], cta       feature callouts with leader lines
  review    photo, review_n (pipeline/data/reviews.json) or quote/author, headline?   big quote card
  compare   photo, headline, left_title, left[], right_title, right[]           other bags vs ours
  colours   photos[{src, name}], headline, sub, cta                  colour picker grid
  bold      photo, lines[], sub, cta, accent, dots?                  big condensed type
  lifestyle photo (full bleed, crop/focus), headline, sub, cta       photo + text box
  split     left, right, headline, sub?, left_label, right_label     two photos side by side
  carousel  photo, headline, label, sub                              1080x1080 card for a carousel
  offer     photo, pct (or big), headline?, kicker?, gift?, price?, was?, sub?, cta    bottom of funnel: huge "50% OFF"
  stars     photo, reviews[n | {n, text}] (2-3, reviews.json), headline?, cta       star row + verbatim review snippets
  checklist photo, ticks[3-5], headline, sub?, offer?, cta          packshot + feature ticks + offer pill

Ad Library layouts (what the top-impression ads look like; new_layouts() lists them for make_batch's static cycle)
  native    photo, headline|caption, pct|badge?, focus?, crop?     a real face-free photo full bleed (cover-fit), no graphic: a small red
                                                                   offer pill in the calmer top corner + one caption in the video
                                                                   caption look (white Montserrat, dark outline, soft shadow) in the
                                                                   lower third; no sub, no CTA. The caption shrinks (1 line only while
                                                                   big, then 2, then 3 lines down to 34 px) before the static fails
  quotes    photo, quotes[{text, author, verified?, stars?}] | reviews[n | {n, text}], pct|badge|offer|price?, gift?, headline?, cta
                                                                   the packshot between two speech-bubble review cards (one when one
                                                                   quote is given; the longer of two is dropped when the packshot would
                                                                   get too little room), the offer line, the CTA pill. No quote given =
                                                                   no static; quotes are never cut or reworded
  value     price?, was?, pct|badge?, photo, headline?, gift?, sub?, cta   price-led on the brand cream: the big price with the was price
                                                                   struck through beside a "50% OFF" tag; with no price a red "50% OFF"
                                                                   plate; then the packshot, the gift label and the CTA. The packshot
                                                                   gets its room first; sub, then headline, go before the static fails
  studio    photo, headline|caption?, pct|badge?, tint?                    the clean packshot: the bag big on a calm seamless backdrop tinted
                                                                   from the bag's own colour (soft glow, soft floor shadow, the bag's colour
                                                                   kept exactly), a small LIBRA CASES wordmark on top, at most ONE short
                                                                   line (serif) and ONE small red offer pill under it. No badge, no CTA
                                                                   button (the ad's own button is the CTA). Needs a white-backdrop packshot
AI scene layouts (a real handbag placed into a generated scene: cafe, street, hallway, flat-lay; a 4:5 PNG, 1792x2240 or 896x1120,
face-checked and quality-gated before it gets here; scene_layouts() lists them, new_layouts() does not: the real-photo cycle never
picks them). All three refuse a missing photo / a face (the DNN check) and never draw a word the spec does not carry:
  scene       photo, caption|headline?, pct|badge?, focus?, crop?, caption_y?   the photo full bleed (cover-fit; 2k is downscaled, a smaller
                                                                   one upscaled + the native crispness step), calm like native: one caption
                                                                   in the video caption look below the bag (lower third, never in the
                                                                   bottom 8%), the offer pill in the calmer top corner; a white / linen
                                                                   flat-lay is fine (no studio-packshot check); no text = the photo alone
  scene_quote photo, quotes[{text, author, verified?, stars?}] | reviews[n | {n, text}], pct|badge|offer?, focus?, crop?, cta?
                                                                   the photo over the top 64% (down to 56% for a long quote), then on the
                                                                   cream ONE verbatim review on a white card (stars, the quote, author,
                                                                   '✓ Verified Buyer' only when verified), the CTA pill; the offer pill sits
                                                                   in the photo's calmer top corner. No quote = no static
  scene_price price?, was?, pct|badge?, photo, gift?, focus?, crop?, cta?   the photo over the top 70% (66% with a gift label), then the real
                                                                   price in one row: big price, beside it the '50% OFF' tag over the struck
                                                                   was price; gift label, CTA. Same checks as value (was above price, pct
                                                                   within 2 points of price / was); with no price a red '50% OFF' plate
Story statics (ideas.py layout 'story', 2026-11-04: the anatomy of the long-running DTC statics, l_story):
  story     photo, look (hook|quote|list|versus|stack), hook, highlight?, sub?, kicker?, points?, rows?, them?, us?, review (reviews.json n),
            review_text? (verbatim), pct|badge?, gift?     the photo of the moment with the hook (marker highlights), the proof (stars + a
                                                                   verbatim review), the % sticker + gift tag and the LIBRA CASES mark
New optional spec keys (all of them are drawn verbatim, nothing is added):
  quotes   [{"text": verbatim quote, "author": "Jenny H.", "verified": false, "stars": true}]   (quotes layout; 'reviews' still works)
  price    "$59.95"      was   "$119.95" (must be above price; with pct, price must be pct % below was, +-2 points, else the static is refused)
  caption  native: the caption line (else headline)      offer   quotes: a ready offer line (else from pct / badge / price)
  focus [fx, fy] / crop [x0, y0, x1, y1]   native, scene*: where the cover-fit looks / a crop of the photo first
  caption_y 0.6-0.9                         scene: the caption's height as a fraction of the canvas (default: the plainest of 0.74-0.88)
No "limited stock", "selling out", "ends tonight" or any other claim is ever drawn: only the words the spec carries. native refuses a
studio packshot (white border) and any photo the strict face check (new_product.count_faces(strict=True), the one lifestyle photos
pass) flags; it cannot tell a cropped head from a body, so feed it make_batch's lifestyle() photos (those drop "statics": false).
A review that mentions a gift or shipping (reviews.json "note") is the caller's to vet before it is passed in.

Typography (client feedback 2026-10-09: more air, smaller headlines, bigger small text, nothing touching): every text
block is placed by its measured ink (ascenders and descenders, not the em box); the block under a headline starts at
least AIR x its own font size below the headline's descender line; lines are balanced (no lone last word, no break after
'+', 'a', '50%' ...). render() checks every static for overlaps between text, pills, badges, panels and the product's own
pixels, and for anything off the canvas: it retries with 5% smaller type, and a static that still collides is not written
(stderr 'FAILED <name>': make_batch's QA then reports it as a failed render, so it never reaches Drive).
"""
import argparse
import functools
import itertools
import json
import math
import os
import re
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, ImageStat, features

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "assets", "fonts")
CREAM, SAND, ESPRESSO, INK = (246, 241, 234), (236, 226, 212), (58, 40, 28), (24, 20, 18)
RED, GOLD, WHITE = (200, 22, 40), (184, 137, 59), (255, 255, 255)
MUTED = (90, 70, 56)
FEAT = {"features": ["lnum"]} if features.check("raqm") else {}   # lining figures: Cormorant's old-style '2in1' reads '2ını'
SCALE = [1.0]    # type scale of the current attempt: render() retries a static with smaller type while anything collides
TRACK = [False]  # True while render() draws a static: drawn elements are recorded in DRAWN for the overlap check
AIR = 0.6        # gap above a text block that follows another one, x its font size (client: more air under headlines)
EDGE = 24        # no text, pill or badge closer than this to the canvas edge
CANVAS = [1350]  # height of the static being rendered (room() scales its minimum photo height with it)


def font(name, size, weight=None):
    size = max(10, int(round(size * SCALE[0])))
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    f.key = (name, size, weight)
    return f


SERIF = lambda s: font("CormorantGaramond.ttf", s, "SemiBold")  # noqa: E731
SANS = lambda s, w="Medium": font("Inter.ttf", s, w)  # noqa: E731
BLACK = lambda s: font("Montserrat.ttf", s, "Black")  # noqa: E731
XB = lambda s: font("Montserrat.ttf", s, "ExtraBold")  # noqa: E731


MASKS = {}   # src -> list of [x0, y0, x1, y1] fractions painted white (baked-in "NEW"/"SALE" badges)


def load(spec_dir, src):
    im = ImageOps.exif_transpose(Image.open(os.path.join(spec_dir, src))).convert("RGB")
    if src in MASKS:
        for x0, y0, x1, y1 in MASKS[src]:     # white-fill baked-in badges on studio-white shots
            # cover the badge with the clean backdrop directly below it (keeps texture on paper backdrops)
            bx0, by0, bx1, by1 = int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)
            im.paste(im.crop((bx0, by1, bx1, by1 + (by1 - by0))), (bx0, by0))
    if src in CROPS:
        x0, y0, x1, y1 = CROPS[src]
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    if src in CARD:
        im._card = True
    return im


def whiten(im, sample=12, knee=236):
    """Lift light-grey studio backgrounds (incl. soft vignettes) to pure white so the multiply blend
    leaves no box: values above `knee` ramp to 255, everything darker (the product) is untouched."""
    w, h = im.size
    px = [im.getpixel((x, y)) for x, y in ((sample, sample), (w - sample, sample), (sample, h - sample), (w - sample, h - sample))]
    if min(min(c) for c in px) < 225:          # not a studio packshot
        return im
    lut = [v if v < knee else int(knee + (v - knee) * (255 - knee) / max(250 - knee, 1)) if v < 250 else 255 for v in range(256)]
    return im.point(lut * 3)


def textured(path, band=0.06):
    """A light but not white backdrop (grey paper or plaster): even after whiten() a multiply blend would leave a visible
    grey box, so it goes in a framed photo card. True when over 30% of the border band stays below 246."""
    im = whiten(ImageOps.exif_transpose(Image.open(path)).convert("RGB")).convert("L")
    im.thumbnail((300, 300))
    w, h = im.size
    b = max(1, int(min(w, h) * band))
    px = [im.getpixel((x, y)) for y in range(h) for x in range(w) if x < b or y < b or x >= w - b or y >= h - b]
    return sum(v < 246 for v in px) / max(len(px), 1) > 0.3


def trim_white(im, thresh=245, pad=12):
    """Crop a white-background packshot to its content box."""
    g = im.convert("L").point(lambda v: 255 if v < thresh else 0)
    box = g.getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    return im.crop((max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, im.width), min(y1 + pad, im.height)))


CROPS = {}  # src -> [x0, y0, x1, y1] fractions kept (cuts baked-in badges off textured shots)
CARD = set()   # srcs shown as a framed photo card instead of a multiply blend (textured backdrops)


# ---------------------------------------------------------------- overlap check
DRAWN = []      # what the static being rendered has drawn (see note()); checked by collisions() after every layout
PROBLEMS = []   # layout-level problems of the current attempt (e.g. no room left for the photo)
_grp = itertools.count(1)


def note(kind, box, host=None, size=0, mask=None, grp=None, circle=None, label=""):
    """Record a drawn element for the overlap check and return its group id. kind: text | mark (stars, ticks, dots) |
    pill | label (a callout or tag box) | badge (circle) | box (a panel or card that holds other elements: pass its id as
    their host) | photo (its box + the product's own pixels as mask). Elements of one group, or hosted (directly or
    further up) by the other, never collide."""
    g = grp or next(_grp)
    if TRACK[0]:
        DRAWN.append(dict(kind=kind, box=tuple(int(round(v)) for v in box), grp=g, host=host, size=size, mask=mask,
                        circle=circle, label=label))
    return g


def _dist(r, s):
    """Gap between two boxes in px (0 when they touch or overlap)."""
    return math.hypot(max(s[0] - r[2], r[0] - s[2], 0), max(s[1] - r[3], r[1] - s[3], 0))


def _mask_hit(p, box, clear):
    """True when box (grown by clear) covers any pixel of photo p's product (the whole photo when it has no mask)."""
    x0, y0, x1, y1 = (max(box[0] - clear, p["box"][0]), max(box[1] - clear, p["box"][1]),
                      min(box[2] + clear, p["box"][2]), min(box[3] + clear, p["box"][3]))
    if x0 >= x1 or y0 >= y1:
        return False
    if p["mask"] is None:
        return True
    ox, oy = p["box"][:2]
    return p["mask"].crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy)).getbbox() is not None


def _cover(p, cx, cy, r):
    """Share of a circle covered by photo p's product pixels."""
    x0, y0, x1, y1 = int(cx - r), int(cy - r), int(cx + r), int(cy + r)
    ox, oy = p["box"][:2]
    m = (p["mask"] or Image.new("L", (p["box"][2] - ox, p["box"][3] - oy), 255)).crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy))
    circ = Image.new("L", m.size, 0)
    ImageDraw.Draw(circ).ellipse([0, 0, m.width - 1, m.height - 1], fill=255)
    hit = ImageChops.multiply(m, circ).histogram()[255]
    return hit / max(circ.histogram()[255], 1)


FREE = ({"badge", "photo"},)   # a sale sticker may sit on the product photo


def _hit(a, b):
    """Why a and b collide, or None."""
    ka, kb = a["kind"], b["kind"]
    if {ka, kb} in FREE or (ka == kb == "photo" and _dist(a["box"], b["box"]) > 0):
        return None
    if "photo" in (ka, kb):
        p, o = (a, b) if ka == "photo" else (b, a)
        if o["kind"] == "photo":
            return "overlap"
        if o["circle"]:
            return "covers the product" if _cover(p, *o["circle"]) > 0.02 else None
        return "touches the product" if _mask_hit(p, o["box"], 4 if o["kind"] == "box" else 10) else None
    text = {"text", "mark"}
    clear = (max(8, 0.4 * min(a["size"] or 20, b["size"] or 20)) if ka in text and kb in text else
             4 if "box" in (ka, kb) else 10)
    if a["circle"] or b["circle"]:
        c, o = (a, b) if a["circle"] else (b, a)
        cx, cy, r = c["circle"]
        if o["circle"]:
            gap = math.hypot(cx - o["circle"][0], cy - o["circle"][1]) - r - o["circle"][2]
        else:
            gap = _dist(o["box"], (cx, cy, cx, cy)) - r
        return f"{gap:.0f}px apart" if gap < clear else None
    gap = _dist(a["box"], b["box"])
    return (f"{gap:.0f}px apart (want {clear:.0f})" if gap > 0 else "overlap") if gap < clear else None


def collisions(W, H):
    """Every pair of recorded elements that overlap or sit too close, plus anything off the canvas: a list of messages."""
    hosts = {e["grp"]: e["host"] for e in DRAWN}

    def up(g):
        seen = set()
        while g is not None and g not in seen:
            seen.add(g)
            g = hosts.get(g)
        return seen
    name = lambda e: f"{e['kind']} '{e['label'][:28]}'" if e["label"] else f"{e['kind']} {list(e['box'])}"  # noqa: E731
    out = []
    for i, a in enumerate(DRAWN):
        x0, y0, x1, y1 = a["box"]
        m = 0 if a["kind"] in ("photo", "box") else EDGE
        if x0 < m or y0 < m or x1 > W - m or y1 > H - m:
            out.append(f"{name(a)} runs off the canvas")
        ua = up(a["grp"])
        for b in DRAWN[i + 1:]:
            if b["grp"] in ua or a["grp"] in up(b["grp"]):
                continue
            why = _hit(a, b)
            if why:
                out.append(f"{name(a)} / {name(b)}: {why}")
    return out


def room(box, min_h=300, what="photo", scale=True):
    """box as ints, with a problem recorded when less than min_h px (on a 1350 px high canvas, scaled for 1080x1080
    unless scale=False) is left for the photo."""
    x0, y0, x1, y1 = (int(v) for v in box)
    min_h = int(min_h * (min(1.0, CANVAS[0] / 1350) if scale else 1))
    if y1 - y0 < min_h:
        PROBLEMS.append(f"only {y1 - y0}px left for the {what} (want {min_h})")
    return (x0, y0, x1, max(y1, y0 + 40))


class LayoutError(Exception):
    pass


# ---------------------------------------------------------------- drawing
def place_packshot(canvas, im, box, trim=True, host=None):
    """Multiply-blend a white-bg photo into box (x0, y0, x1, y1) on an RGB canvas, centred, aspect kept."""
    if getattr(im, "_card", False):
        x0, y0, x1, y1 = box
        s = min((x1 - x0) / im.width, (y1 - y0) / im.height)
        im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        px, py = x0 + ((x1 - x0) - im2.width) // 2, y0 + ((y1 - y0) - im2.height) // 2
        mask = Image.new("L", im2.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, im2.width - 1, im2.height - 1], radius=28, fill=255)
        sh = Image.new("L", (im2.width + 60, im2.height + 60), 0)
        ImageDraw.Draw(sh).rounded_rectangle([30, 30, im2.width + 30, im2.height + 30], radius=28, fill=70)
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        canvas.paste((0, 0, 0), (px - 24, py - 18), ImageChops.multiply(sh, Image.new("L", sh.size, 255)))
        canvas.paste(im2, (px, py), mask)
        note("photo", (px, py, px + im2.width, py + im2.height), host=host)
        return (px, py, px + im2.width, py + im2.height)
    im = whiten(im)
    if trim:
        im = trim_white(im)
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / im.width, (y1 - y0) / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    px, py = x0 + ((x1 - x0) - im.width) // 2, y0 + ((y1 - y0) - im.height) // 2
    region = canvas.crop((px, py, px + im.width, py + im.height))
    canvas.paste(ImageChops.multiply(region, im), (px, py))
    if TRACK[0]:   # the product's own pixels (contact shadow included): nothing printed may touch them
        m = im.convert("L").point(lambda v: 255 if v < 226 else 0).filter(ImageFilter.MinFilter(5))
        note("photo", (px, py, px + im.width, py + im.height), host=host, mask=m)
    return (px, py, px + im.width, py + im.height)


def packshot_aspect(im):
    """Width / height of a packshot's content (after the same whiten + trim place_packshot does)."""
    if getattr(im, "_card", False):
        return im.width / im.height
    t = trim_white(whiten(im))
    return t.width / t.height


_MET = {}


def metrics(f):
    """(ascent, descent) of a font's ink in px: the tallest ascender ('b', 'd', 'H') above the baseline and the deepest
    descender ('g', 'y') below it. Text is placed by these, not by the em box, so a 'y' never reaches the line below."""
    k = getattr(f, "key", None) or (getattr(f, "path", ""), f.size)
    if k not in _MET:
        _MET[k] = (-f.getbbox("Hbdfhklt", anchor="ls", **FEAT)[1], f.getbbox("gjpqy", anchor="ls", **FEAT)[3])
    return _MET[k]


BAD_END = {"+", "&", "a", "an", "the", "and", "or", "of", "for", "with", "to", "your", "my", "in", "on", "at", "by",
           "free", "-", "–", "—", "·"}


def _balance(ws, n, tl, max_w):
    """ws split into n lines that all fit max_w: the widest line as narrow as possible, a break after '+', 'a', 'the',
    '50%' or a number counting as a quarter of the width; None when no split fits."""
    bad = lambda w: w.lower() in BAD_END or w.endswith("%") or w.isdigit()  # noqa: E731
    cost = lambda r: r[0] + 0.25 * max_w * r[1]  # noqa: E731

    @functools.lru_cache(None)
    def go(i, k):           # (widest, bad breaks, break indexes) for ws[i:] in k lines
        if k == 1:
            w = tl(" ".join(ws[i:]))
            return (w, 0, ()) if w <= max_w else None
        best = None
        for j in range(i + 1, len(ws) - k + 2):
            w = tl(" ".join(ws[i:j]))
            if w > max_w:
                break
            r = go(j, k - 1)
            if r:
                cand = (max(w, r[0]), r[1] + bad(ws[j - 1]), (j,) + r[2])
                if best is None or cost(cand) < cost(best):
                    best = cand
        return best
    r = go(0, n)
    if not r:
        return None
    cuts = (0,) + r[2] + (len(ws),)
    return [" ".join(ws[a:b]) for a, b in zip(cuts, cuts[1:])]


def wrap(d, text, f, max_w, balance=False):
    """Lines of text that fit max_w ('\\n' forces a break). balance: as many lines as a greedy wrap, but even in length and
    never broken after '+', 'a', 'the', '50%' (no lone last word: 'hand making / these bags')."""
    tl = lambda s: d.textlength(s, font=f, **FEAT)  # noqa: E731
    out = []
    for para in text.split("\n"):
        ws, cur, lines = para.split(), "", []
        for w in ws:
            t = (cur + " " + w).strip()
            if cur and tl(t) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
        if balance and len(lines) > 1:
            lines = _balance(tuple(ws), len(lines), tl, max_w) or lines
        elif len(lines) > 1 and " " not in lines[-1] and lines[-2].count(" ") > 1:     # no lone last word
            a, b = lines[-2].rsplit(" ", 1)
            if tl(b + " " + lines[-1]) <= max_w:
                lines[-2:] = [a, b + " " + lines[-1]]
        out += lines
    return out


def put(d, text, f, fill, top, max_w, cx=None, x=None, lh=1.12, host=None, balance=None, dry=False, kind="text", stroke=0,
        stroke_fill=(20, 20, 20)):
    """Draw text wrapped to max_w (or a list of ready lines; fill may be a colour per line) with the first line's ink top
    at `top`, centred on cx or left-aligned at x. Returns the block's bottom: the descender line under the last
    baseline (the real ink bottom for all-caps text), so whatever the caller puts below never meets a 'g' or a 'y'.
    balance (default: centred text and short phrases, not a left-aligned paragraph): see wrap(). dry: measure only.
    stroke: outline width in px (native captions); the measured bottom and the overlap box include it."""
    if not text:
        return top
    if balance is None:
        balance = x is None or len(text) < 70
    lines = list(text) if isinstance(text, (list, tuple)) else wrap(d, text, f, max_w, balance)
    asc, desc = metrics(f)
    caps = not any(ch.islower() for ch in "".join(lines))
    step = max(int(f.size * lh), asc + (0 if caps else desc) + int(f.size * 0.14))
    g, base, low = next(_grp), top + asc, top
    sk, bk = (dict(stroke_width=stroke, stroke_fill=stroke_fill), dict(stroke_width=stroke)) if stroke else ({}, {})  # (none: as before)
    if x is None and cx is None:
        cx = d.im.size[0] / 2
    for k, ln in enumerate(lines):
        tx = x if cx is None else cx - d.textlength(ln, font=f, **FEAT) / 2
        if ln.strip():
            bb = d.textbbox((tx, base), ln, font=f, anchor="ls", **bk, **FEAT)
            low = max(low, bb[3])
            if not dry:
                d.text((tx, base), ln, font=f, fill=fill[k] if isinstance(fill, list) else fill, anchor="ls", **sk, **FEAT)
                note(kind, bb, host=host, size=f.size, grp=g, label=ln)
        base += step
    return max(low, base - step + (0 if caps else desc))


def air(f_next, f_prev=None, k=AIR):
    """Gap between a text block and the next one: k x the next font size, and at least 0.3 x a big headline above it."""
    return int(max(k * f_next.size, 0.3 * f_prev.size if f_prev else 0, 16))


def width(d, text, f):
    return d.textlength(text, font=f, **FEAT)


def text_c(d, W, y, text, f, fill, max_w=None, lh=1.12):
    """Centred text block from y (its ink top); returns its bottom (kept for older callers: see put())."""
    return put(d, text, f, fill, y, max_w or W - 120, cx=W / 2, lh=lh) + 10


def fit_font(d, text, maker, size, max_w, min_size=40):
    f = maker(size)
    longest = lambda f: max(d.textlength(t, font=f, **FEAT) for t in text.split("\n"))  # noqa: E731
    while longest(f) > max_w and size > min_size:
        size -= 4
        f = maker(size)
    return f


def fit(d, text, maker, size, max_w, lines=2, min_size=40):
    """The biggest font (from size down) at which text wraps to at most `lines` lines within max_w, no word cut; one line
    when that only costs up to 14% of the size ('Your everyday bag vs Hobo Bag' on one line, not broken after 'everyday')."""
    if lines > 1 and "\n" not in text:
        one = fit(d, text, maker, size, max_w, 1, max(min_size, int(size * 0.86)))
        if width(d, text, one) <= max_w:
            return one
    while True:
        f = maker(size)
        ls = wrap(d, text, f, max_w)
        if size <= min_size or (len(ls) <= lines and max(width(d, x, f) for x in ls) <= max_w):
            return f
        size -= 4


def pill(d, W, y, text, bg=ESPRESSO, fg=WHITE, size=36, host=None, cx=None, bold=False, dry=False):
    """A rounded button centred on cx (default the canvas centre) from y; returns its bottom."""
    f = XB(size) if bold else font("Inter.ttf", size, "SemiBold")
    h, w = int(f.size * 2.4), width(d, text, f) + 3 * f.size
    if dry:
        return y + h
    x = (W / 2 if cx is None else cx) - w / 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=bg)
    d.text((x + w / 2, y + h / 2), text, font=f, fill=fg, anchor="mm", **FEAT)
    note("pill", (x, y, x + w, y + h), host=host, label=text)
    return y + h


def badge(canvas, cx, cy, r, top, big, bottom, colour=RED, angle=-12, host=None):
    lay = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([10, 10, 10 + 2 * r, 10 + 2 * r], fill=colour + (255,))
    d.ellipse([22, 22, 2 * r - 2, 2 * r - 2], outline=(255, 255, 255, 170), width=3)
    fb, fs = BLACK(int(r * 0.62 / SCALE[0])), XB(int(r * 0.2 / SCALE[0]))     # the sticker keeps its size
    for txt, f, dy in ((top, fs, -0.42), (big, fb, -0.12), (bottom, fs, 0.36)):
        if txt:
            tw = d.textlength(txt, font=f)
            d.text((10 + r - tw / 2, 10 + r + dy * r - f.size * 0.35 + (0 if f is fs else -r * 0.05)), txt, font=f, fill=WHITE)
    lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 80), mask=lay.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(sh, (int(cx - lay.width / 2 + 6), int(cy - lay.height / 2 + 10)))
    canvas.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    return note("badge", (cx - r, cy - r, cx + r, cy + r), circle=(cx, cy, r), host=host, label=big)


def auto_badge(canvas, b, r, photo, host=None):
    """The sale badge at the photo's top-right corner (or half above it, then the other corners) where it hits no text,
    pill or panel and does not touch the product (else covers at most 12% of it, else wherever it covers least)."""
    W, H = canvas.size
    x0, y0, x1, y1 = photo
    spots = [(x1 - 0.15 * r, y0 + 1.05 * r), (x1 - 0.5 * r, y0 - 0.25 * r), (x1 - 0.6 * r, y0 - 0.7 * r),
             (x0 + 0.15 * r, y0 + 1.05 * r), (x0 + 0.5 * r, y0 - 0.25 * r), (x1 - 0.15 * r, y1 - 1.05 * r),
             (x0 + 0.15 * r, y1 - 1.05 * r)]
    spots = [(min(max(cx, EDGE + r + 6), W - EDGE - r - 6), min(max(cy, EDGE + r + 6), H - EDGE - r - 6)) for cx, cy in spots]
    photos = [e for e in DRAWN if e["kind"] == "photo"]
    best = None
    for k, (cx, cy) in enumerate(spots):
        probe = dict(kind="badge", box=(cx - r, cy - r, cx + r, cy + r), circle=(cx, cy, r), size=0, mask=None)
        hit = any(_hit(probe, e) for e in DRAWN if e["kind"] != "photo" and e["grp"] != host)
        cover = max([_cover(p, cx, cy, r) for p in photos] or [0])
        score = (hit, 0 if cover < 0.003 else 1 if cover <= 0.12 else 2, cover if cover > 0.12 else k)
        if best is None or score < best[0]:
            best = (score, cx, cy)
    badge(canvas, best[1], best[2], r, b.get("top", ""), b["big"], b.get("bottom", ""), host=host)


def brand_mark(d, W, y, colour=ESPRESSO):
    """LIBRA CASES letter-spaced, ink top at y; returns its bottom."""
    return put(d, ["L I B R A   C A S E S"], font("Inter.ttf", 26, "SemiBold"), colour, y, W, cx=W / 2)


def spaced(t):
    """Letter-spaced caps for small labels: 'FINAL SALE' -> 'F I N A L   S A L E'."""
    return "   ".join(" ".join(w) for w in t.upper().split())


def stars(d, x, y, s=40, colour=GOLD, host=None):
    for k in range(5):
        cx, cy, r = x + k * (s + 8) + s / 2, y + s / 2, s / 2
        pts = [(cx + (r if j % 2 == 0 else r * 0.45) * math.cos(math.pi / 2 + j * math.pi / 5),
                cy - (r if j % 2 == 0 else r * 0.45) * math.sin(math.pi / 2 + j * math.pi / 5)) for j in range(10)]
        d.polygon(pts, fill=colour)
    note("mark", (x, y, x + 5 * s + 32, y + s), host=host, label="stars")
    return y + s


def tick(d, cx, cy, r, bg=GOLD, fg=WHITE, host=None):
    """A check mark in a filled circle."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.34), (cx + r * 0.46, cy - r * 0.32)], fill=fg,
           width=max(3, int(r * 0.24)), joint="curve")
    note("mark", (cx - r, cy - r, cx + r, cy + r), host=host)


def cross(d, cx, cy, r, bg=(190, 120, 112), fg=WHITE, host=None):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    k, w = r * 0.36, max(3, int(r * 0.22))
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=fg, width=w)
    d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=fg, width=w)
    note("mark", (cx - r, cy - r, cx + r, cy + r), host=host)


def tick_list(d, items, f, x, top, max_w, mark=tick, colour=ESPRESSO, gap=None, host=None, dry=False, r=None):
    """Items as rows of mark + text (left-aligned at x, mark centred on the first line's x-height); returns the bottom."""
    asc = metrics(f)[0]
    r = r or int(f.size * 0.6)
    y = top
    for k, it in enumerate(items):
        if k:
            y += gap if gap is not None else int(f.size * 0.75)
        t0 = y + max(0, r - asc * 0.62)       # the mark's top never above the row's top
        if not dry:
            mark(d, x + r, t0 + asc * 0.62, r, host=host)
        y = max(put(d, it, f, colour, t0, max_w - 2 * r - int(f.size * 0.55), x=x + 2 * r + int(f.size * 0.55), lh=1.18,
                    host=host, dry=dry), t0 + asc * 0.62 + r)
    return y


# ---------------------------------------------------------------- layouts
def l_hero(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    y = brand_mark(d, W, 58)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 98), W - 140, 2)
    y = put(d, a["headline"], fh, ESPRESSO, y + 46, W - 140, lh=1.0)
    if a.get("sub"):
        fs = SANS(42)
        y = put(d, a["sub"], fs, MUTED, y + air(fs, fh), W - 190, lh=1.3)
    py = H - 175
    box = place_packshot(c, load(sd, a["photo"]), room((90, y + 52, W - 90, py - 44)))
    c = c.convert("RGBA")
    b_ = a.get("badge") or ({"top": "", "big": f"{int(a['pct'])}%", "bottom": "OFF"} if a.get("pct") else None)
    if b_:                 # (Wouter 2026-11-04: every static shows the offer: a hero without its own badge gets the % one)
        auto_badge(c, b_, 116, box)
    pill(ImageDraw.Draw(c), W, py, a.get("cta", "Shop now"))
    return c


def l_promo(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), ESPRESSO)
    d = ImageDraw.Draw(c)
    m, py = 46, H - 175
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 84), W - 140, 2)
    y = put(d, a["headline"], fh, (250, 236, 214), 62, W - 140, lh=1.0)
    top, bot = max(y + 46, 170), py - 50
    panel = note("box", (m, top, W - m, bot))
    d.rounded_rectangle([m, top, W - m, bot], radius=28, fill=CREAM)
    y = top + 44
    if a.get("sub"):
        y = put(d, a["sub"], SANS(40, "SemiBold"), ESPRESSO, y, W - 2 * m - 120, host=panel)
    feats, fy = a.get("features", []), bot - 32
    if feats:
        f = SANS(32, "SemiBold")
        fw = (W - 2 * m - 60) / len(feats)
        hs = [put(d, t, f, ESPRESSO, 0, fw - 52, dry=True, lh=1.2) for t in feats]
        bh = max(hs) + 56
        fy -= bh
        for i, t in enumerate(feats):
            x0 = m + 30 + i * fw
            fb = note("box", (x0 + 8, fy, x0 + fw - 8, fy + bh), host=panel)
            d.rounded_rectangle([x0 + 8, fy, x0 + fw - 8, fy + bh], radius=18, fill=SAND)
            put(d, t, f, ESPRESSO, fy + (bh - hs[i]) / 2, fw - 52, cx=x0 + fw / 2, lh=1.2, host=fb)
    box = place_packshot(c, load(sd, a["photo"]), room((m + 70, y + 36, W - m - 70, fy - 30), 280), host=panel)
    c = c.convert("RGBA")
    if a.get("badge"):
        auto_badge(c, a["badge"], 112, box, host=panel)
    pill(ImageDraw.Draw(c), W, py, a.get("cta", "Shop now"), bg=RED)
    return c


def l_callouts(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 86), W - 120, 2)
    y = put(d, a["headline"], fh, ESPRESSO, 70, W - 120, lh=1.0)
    py = H - 165
    bx = place_packshot(c, load(sd, a["photo"]), tuple(a.get("photo_box") or room((250, y + 48, W - 250, py - 50))))
    f = SANS(a.get("psize", 34), "SemiBold")
    for p in a["points"]:
        # p.x, p.y are fractions of the placed photo box; tx, ty canvas pixels for the label (kept under the headline)
        px = bx[0] + p["x"] * (bx[2] - bx[0])
        py_ = bx[1] + p["y"] * (bx[3] - bx[1])
        lx = p["tx"]
        for mw in (260, 210, 170):      # a narrower label (more lines) when no spot beside the product is free
            lines = wrap(d, p["text"], f, mw, True)
            tw = max(width(d, x, f) for x in lines)
            bw, bh = tw + 44, put(d, lines, f, ESPRESSO, 0, 400, x=0, lh=1.2, dry=True) + 40
            x0 = lx if lx < W / 2 else lx - bw
            ly = free_y(x0, max(p["ty"], y + 36), bw, bh, y + 36, py - 30)
            if ly is not None:
                break
        ly = max(p["ty"], y + 36) if ly is None else ly
        d.line([(px, py_), (x0 + (bw if lx < W / 2 else 0), ly + bh / 2)], fill=GOLD, width=3)
        d.ellipse([px - 9, py_ - 9, px + 9, py_ + 9], fill=GOLD, outline=WHITE, width=3)
        lb = note("label", (x0, ly, x0 + bw, ly + bh), label=p["text"])
        d.rounded_rectangle([x0, ly, x0 + bw, ly + bh], radius=16, fill=WHITE, outline=(226, 214, 198), width=2)
        put(d, lines, f, ESPRESSO, ly + 20, 400, x=x0 + 22, lh=1.2, host=lb)
    pill(d, W, py, a.get("cta", "Shop now"))
    return c.convert("RGBA")


def free_y(x0, y0, w, h, lo, hi, step=24, reach=10):
    """The y nearest y0 (within lo..hi) where a w x h label at x0 touches nothing drawn so far (the product, text, other
    labels); None when none is."""
    for k in range(2 * reach + 1):
        y = y0 + (k + 1) // 2 * step * (1 if k % 2 else -1)
        if lo <= y and y + h <= hi:
            probe = dict(kind="label", box=(x0, y, x0 + w, y + h), size=0, mask=None, circle=None)
            if not any(_hit(probe, e) for e in DRAWN):
                return y
    return None


def review_text(n):
    r = next(x for x in json.load(open(os.path.join(HERE, "data", "reviews.json")))["reviews"] if x["n"] == n)
    return r["text"], r["name"], r.get("verified")


def name_line(d, x, top, name, verified, fn, host=None, label="Verified customer"):
    """'— Name  ✓ Verified customer' (label) from top (ink top of the name); returns the bottom."""
    fv = SANS(28)
    bot = put(d, "— " + name, fn, ESPRESSO, top, 900, x=x, host=host)
    if verified:
        put(d, "✓ " + label, fv, (70, 120, 70), top + metrics(fn)[0] - metrics(fv)[0], 600,
            x=x + width(d, "— " + name, fn) + 20, host=host)
    return bot


def l_review(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", SAND)))
    d = ImageDraw.Draw(c)
    if a.get("review_n"):
        quote, name, verified = review_text(a["review_n"])
    else:
        quote, name, verified = a["quote"], a.get("author", a.get("name")), a.get("verified", True)
    y = 110
    if a.get("headline"):
        fh = fit(d, a["headline"], SERIF, a.get("hsize", 76), W - 140, 2)
        y = put(d, a["headline"], fh, ESPRESSO, 70, W - 140, lh=1.0) + 48
    fq, fn = SERIF(a.get("qsize", 50)), SANS(34, "SemiBold")
    q = "“" + quote + "”"
    qtop = y + 56 + 40 + 36
    qbot = put(d, q, fq, INK, qtop, W - 260, x=130, balance=False, dry=True)
    ntop = qbot + air(fn)
    cb = ntop + sum(metrics(fn)) + 56
    card = note("box", (70, y, W - 70, cb))
    d.rounded_rectangle([70, y, W - 70, cb], radius=34, fill=WHITE)
    stars(d, 130, y + 56, host=card)
    put(d, q, fq, INK, qtop, W - 260, x=130, balance=False, host=card)
    name_line(d, 130, ntop, name, verified, fn, host=card)
    py = H - 165
    place_packshot(c, load(sd, a["photo"]), room((160, cb + 44, W - 160, py - 40), 280))
    pill(d, W, py, a.get("cta", "Shop now"))
    return c.convert("RGBA")


def l_compare(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 82), W - 120, 2)
    y = put(d, a["headline"], fh, ESPRESSO, 64, W - 120, lh=1.0)
    py = H - 165
    cw = (W - 150) / 2
    fi = SANS(34, "Medium")
    cols = ((a["left_title"], a["left"], False), (a["right_title"], a["right"], True))

    def body(x0, top, title, items, good, dry, host=None):
        yy = put(d, title, fit_font(d, title, XB, 40, cw - 60, 26), WHITE if good else (110, 100, 92), top, cw - 60,
                 cx=x0 + cw / 2, host=host, dry=dry)
        return tick_list(d, items, fi, x0 + 34, yy + 34, cw - 64, mark=tick if good else cross,
                         colour=WHITE if good else (110, 100, 92), gap=26, host=host, dry=dry, r=19)
    ch = max(body(0, 0, t, it, g, True) for t, it, g in cols) + 40 + 44
    ctop = py - 46 - ch
    place_packshot(c, load(sd, a["photo"]), room((280, y + 40, W - 280, ctop - 36), 260))
    for k, (title, items, good) in enumerate(cols):
        x0 = 60 + k * (cw + 30)
        col = note("box", (x0, ctop, x0 + cw, ctop + ch))
        d.rounded_rectangle([x0, ctop, x0 + cw, ctop + ch], radius=26, fill=(ESPRESSO if good else (226, 220, 212)))
        body(x0, ctop + 40, title, items, good, False, col)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


def l_colours(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 88), W - 120, 2)
    y = put(d, a["headline"], fh, ESPRESSO, 64, W - 120, lh=1.0)
    if a.get("sub"):
        fs = SANS(40)
        y = put(d, a["sub"], fs, MUTED, y + air(fs, fh), W - 180, lh=1.3)
    ph = a["photos"]
    py = H - 165
    gx, gy0, gy1 = 50, y + 40, py - 40
    if a.get("pct"):       # (Wouter 2026-11-04: every static shows the offer: the red % pill above the CTA)
        if not 5 <= int(a["pct"]) <= 90:
            raise ValueError(f"colours: pct {a['pct']} out of range")
        off = f"{int(a['pct'])}% OFF"
        oh = pill(d, W, 0, off, size=40, bold=True, dry=True)
        pill(d, W, py - 24 - oh, off, bg=RED, size=40, bold=True)
        gy1 = py - 24 - oh - 40
    f = SANS(32, "SemiBold")
    nh = sum(metrics(f))
    asp = packshot_aspect(load(sd, ph[0]["src"]))

    def shown(cols):        # total photo area of a grid with this many columns
        rows = math.ceil(len(ph) / cols)
        cw, chh = (W - 2 * gx) / cols - 60, (gy1 - gy0) / rows - 76 - nh
        s = min(cw / asp, chh) if cw > 0 and chh > 0 else 0
        return s * s * asp * len(ph) * (0.9 if rows * cols - len(ph) > 1 else 1)
    cols = max((1, 2, 3), key=shown) if len(ph) > 1 else 1
    rows = math.ceil(len(ph) / cols)
    cw, chh = (W - 2 * gx) / cols, (gy1 - gy0) / rows
    for i, p in enumerate(ph):
        left = len(ph) - (i // cols) * cols         # a short last row is centred
        x0, y0 = gx + (i % cols) * cw + (cols - left) * cw / 2 * (left < cols), gy0 + (i // cols) * chh
        cell = note("box", (x0 + 10, y0 + 10, x0 + cw - 10, y0 + chh - 10))
        d.rounded_rectangle([x0 + 10, y0 + 10, x0 + cw - 10, y0 + chh - 10], radius=22, fill=WHITE)
        ntop = y0 + chh - 10 - 22 - nh
        place_packshot(c, load(sd, p["src"]), room((x0 + 30, y0 + 28, x0 + cw - 30, ntop - 16), 120), host=cell)
        if p.get("name"):
            put(d, p["name"], f, ESPRESSO, ntop, cw - 40, cx=x0 + cw / 2, host=cell)
    pill(d, W, py, a.get("cta", "Shop now"))
    return c.convert("RGBA")


def l_bold(a, sd):
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", WHITE)))
    d = ImageDraw.Draw(c)
    acc = tuple(a.get("accent", RED))
    lines = a["lines"]
    fb = min((fit_font(d, ln, BLACK, a.get("size_px", 122), W - 110) for ln in lines), key=lambda f: f.size)  # one size
    y = put(d, lines, fb, [acc if i in a.get("accent_lines", [0]) else INK for i in range(len(lines))], 74, W, lh=1.0)
    if a.get("sub"):
        fs = SANS(42, "SemiBold")
        y = put(d, a["sub"], fs, (70, 60, 52), y + max(air(fs, fb), int(0.4 * fb.size)), W - 170, lh=1.3)
    py = H - 160
    bottom = py - 40
    if a.get("dots"):
        n, ds = len(a["dots"]), 44
        x = W / 2 - (n * 60 - 16) / 2
        dy = py - 34 - ds
        for col in a["dots"]:
            d.ellipse([x, dy, x + ds, dy + ds], fill=tuple(col), outline=(200, 200, 200), width=2)
            x += 60
        note("mark", (W / 2 - (n * 60 - 16) / 2, dy, W / 2 + (n * 60 - 16) / 2, dy + ds), label="colour dots")
        bottom = dy - 30
    place_packshot(c, load(sd, a["photo"]), room((110, y + 48, W - 110, bottom)))
    pill(d, W, py, a.get("cta", "Shop now"), bg=INK)
    return c.convert("RGBA")


def l_lifestyle(a, sd):
    W, H = a.get("size", [1080, 1350])
    im = load(sd, a["photo"])
    if a.get("crop"):
        x0, y0, x1, y1 = a["crop"]
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    c = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=tuple(a.get("focus", [0.5, 0.5]))).convert("RGBA")
    d = ImageDraw.Draw(c)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 86), W - 180, 2)
    fs = SANS(38)
    hh = put(d, a["headline"], fh, ESPRESSO, 0, W - 180, lh=1.02, dry=True)
    sh = air(fs, fh) + put(d, a["sub"], fs, MUTED, 0, W - 220, lh=1.3, dry=True) if a.get("sub") else 0
    bh = 48 + hh + sh + 36 + (pill(d, W, 0, a.get("cta", "Shop now"), size=32, dry=True)) + 44
    by = 60 if a.get("text_pos", "bottom") == "top" else H - bh - 50
    c.alpha_composite(Image.new("RGBA", (W - 100, bh), CREAM + (238,)), (50, by))
    d = ImageDraw.Draw(c)
    panel = note("box", (50, by, W - 50, by + bh))
    y = put(d, a["headline"], fh, ESPRESSO, by + 48, W - 180, lh=1.02, host=panel)
    if a.get("sub"):
        y = put(d, a["sub"], fs, MUTED, y + air(fs, fh), W - 220, lh=1.3, host=panel)
    pill(d, W, y + 36, a.get("cta", "Shop now"), size=32, host=panel)
    return c


def tag(d, cx, top, text, bg, f=None, host=None, kind="label"):
    """A small rounded tag (XB caps) centred on cx; returns its box."""
    f = f or XB(34)
    tw, (asc, _) = width(d, text, f), metrics(f)
    w, h = tw + 1.4 * f.size, asc + f.size
    box = (cx - w / 2, top, cx + w / 2, top + h)
    g = note(kind, box, host=host, label=text)
    d.rounded_rectangle(box, radius=h / 2, fill=bg)
    d.text((cx, top + h / 2 + asc / 2), text, font=f, fill=WHITE, anchor="ms", **FEAT)
    return box, g


def l_split(a, sd):
    """Before / after: two photos side by side under a headline."""
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 82), W - 120, 2)
    y = put(d, a["headline"], fh, ESPRESSO, 56, W - 120, lh=1.0)
    if a.get("sub"):
        fs = SANS(38)
        y = put(d, a["sub"], fs, MUTED, y + air(fs, fh), W - 180, lh=1.3)
    py = H - 165
    top, bot, g = y + 40, py - 40, 24
    room((0, top, 0, bot), 360, "photos")
    bot = max(bot, top + 40)
    cw = (W - 100 - g) // 2
    for k, (src, lab) in enumerate(((a["left"], a.get("left_label", "BEFORE")), (a["right"], a.get("right_label", "AFTER")))):
        x0 = 50 + k * (cw + g)
        ph = ImageOps.fit(load(sd, src).convert("RGB"), (cw, bot - top), Image.LANCZOS, centering=tuple(a.get("focus", [0.5, 0.5])))
        m = Image.new("L", ph.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], radius=26, fill=255)
        c.paste(ph, (x0, top), m)
        cell = note("box", (x0, top, x0 + cw, bot))
        tag(d, x0 + cw / 2, top + 24, lab, RED if k else INK, host=cell)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


def l_carousel(a, sd):
    W, H = a.get("size", [1080, 1080])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 70), W - 120, 2)
    y = put(d, a["headline"], fh, ESPRESSO, 52, W - 120, lh=1.0)
    bot = H - 60
    if a.get("sub"):
        fs = SANS(40, "SemiBold")
        bot = H - 56 - put(d, a["sub"], fs, ESPRESSO, 0, W - 120, dry=True)
        put(d, a["sub"], fs, ESPRESSO, bot, W - 120)
    box = place_packshot(c, load(sd, a["photo"]), room((120, y + 40, W - 120, bot - 36), 260))
    if a.get("label"):
        f = BLACK(64)
        asc = metrics(f)[0]
        tw, h = width(d, a["label"], f), asc + 52
        x0, y0 = 60, max(y + 30, box[1])
        note("label", (x0, y0, x0 + tw + 60, y0 + h), label=a["label"])
        d.rounded_rectangle([x0, y0, x0 + tw + 60, y0 + h], radius=h / 2, fill=ESPRESSO)
        d.text((x0 + 30, y0 + h / 2 + asc / 2), a["label"], font=f, fill=WHITE, anchor="ls", **FEAT)
    return c.convert("RGBA")


# ---------------------------------------------------------------- bottom of funnel (the Hobo Bag static that converts)
def l_offer(a, sd):
    """The deal first: huge '50% OFF', the product name, an optional price line, the packshot, the gift ribbon and the
    CTA. Every number and gift comes from the spec (make_batch reads them from the site): nothing is made up here."""
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    big = a.get("big") or f"{int(a['pct'])}% OFF"
    if not a.get("big") and not 5 <= int(a["pct"]) <= 90:
        raise ValueError(f"offer: pct {a['pct']} is not a real discount")
    y = brand_mark(d, W, 54)
    if a.get("kicker"):
        y = put(d, [spaced(a["kicker"])], fit_font(d, spaced(a["kicker"]), XB, 30, W - 120, 18), ESPRESSO, y + 40, W - 100)
    fb = fit_font(d, big, BLACK, a.get("bsize", 200), W - 110, 80)
    y = put(d, big, fb, RED, y + (30 if a.get("kicker") else 42), W, lh=1.0)
    prev = fb
    if a.get("headline"):
        fh = fit(d, a["headline"], SERIF, a.get("hsize", 72), W - 160, 1)
        y = put(d, a["headline"], fh, ESPRESSO, y + air(fh, k=0.5), W - 160, lh=1.0)
        prev = fh
    if a.get("price"):
        fp, fw = XB(58), SANS(42)
        top = y + air(fp, prev, 0.5)
        pw, ww = width(d, a["price"], fp), (width(d, a["was"], fw) + 24 if a.get("was") else 0)
        x = W / 2 - (pw + ww) / 2
        base = top + metrics(fp)[0]
        g = next(_grp)
        d.text((x, base), a["price"], font=fp, fill=INK, anchor="ls", **FEAT)
        note("text", d.textbbox((x, base), a["price"], font=fp, anchor="ls", **FEAT), size=fp.size, grp=g, label=a["price"])
        y = base + metrics(fp)[1]
        if a.get("was"):
            wx = x + pw + 24
            bb = d.textbbox((wx, base), a["was"], font=fw, anchor="ls", **FEAT)
            d.text((wx, base), a["was"], font=fw, fill=(150, 136, 124), anchor="ls", **FEAT)
            mid = (bb[1] + bb[3]) / 2
            d.line([(bb[0] - 4, mid), (bb[2] + 4, mid)], fill=(150, 136, 124), width=max(2, fw.size // 14))
            note("text", bb, size=fw.size, grp=g, label=a["was"])
        prev = fp
    if a.get("sub"):
        fs = SANS(36)
        y = put(d, a["sub"], fs, MUTED, y + air(fs, prev, 0.5), W - 180, lh=1.3)
    py = H - 170
    bot = py - 40
    if a.get("gift"):
        g = "+ " + re.sub(r"^\+\s*", "", a["gift"]).upper()
        fg = fit_font(d, g, XB, 34, W - 220, 22)
        asc = metrics(fg)[0]
        h = asc + int(fg.size * 1.15)
        w = width(d, g, fg) + 2 * fg.size
        gy = py - 34 - h
        rb = note("label", (W / 2 - w / 2, gy, W / 2 + w / 2, gy + h), label=g)
        d.rounded_rectangle([W / 2 - w / 2, gy, W / 2 + w / 2, gy + h], radius=14, fill=SAND)
        d.text((W / 2, gy + h / 2 + asc / 2), g, font=fg, fill=ESPRESSO, anchor="ms", **FEAT)
        note("text", (W / 2 - w / 2 + fg.size, gy + h / 2 - asc / 2, W / 2 + w / 2 - fg.size, gy + h / 2 + asc / 2),
            host=rb, size=fg.size, label=g)
        bot = gy - 28
    place_packshot(c, load(sd, a["photo"]), room((110, y + 44, W - 110, bot), 340))
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


POSITIVE = re.compile(r"\b(love|loved|best|quality|amazing|perfect|stylish|compartments?|pockets?|compliments|adores?|spacious|"
                      r"comfortable|versatile|holds|fits|pleased|chic|recommend)\b", re.I)
NOT_SNIPPET = re.compile(r"\b(free|gift|wallet|shipping|arrived|price|discount|order|cheap|(?:\d+|one|two|three|four|five|six|"
                         r"seven|few|couple of) days?)\b", re.I)          # offers and delivery times change


def snippet(text, max_chars=110):
    """The best short verbatim piece of a review: 1-2 consecutive whole sentences as written, nothing about gifts,
    prices or delivery (offers change), the most positive words first, about 55 characters."""
    t = re.sub(r"\s+", " ", text).strip()
    spans = [m.span() for m in re.finditer(r"[^.!?]+[.!?]+", t)]
    best = None
    for i in range(len(spans)):
        for j in (i, i + 1):
            if j >= len(spans):
                break
            run = t[spans[i][0]:spans[j][1]].strip()
            if len(run) > max_chars or NOT_SNIPPET.search(run) or len(run.split()) < 3 or re.search(r"[.!?][A-Za-z]", run):
                continue
            score = (len(POSITIVE.findall(run)), -abs(len(run) - 55))
            if best is None or score > best[0]:
                best = (score, run)
    return best[1] if best else None


def review_snippets(items):
    """[(snippet, name, verified)] for stars: items are review numbers (reviews.json, best sentence picked) or
    {n, text} (text must be a verbatim part of that review) or {quote, author}."""
    revs = {r["n"]: r for r in json.load(open(os.path.join(HERE, "data", "reviews.json")))["reviews"]}
    norm = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
    out = []
    for it in items:
        if isinstance(it, dict) and "quote" in it:
            out.append((it["quote"], it["author"], it.get("verified", False)))
            continue
        n = it["n"] if isinstance(it, dict) else int(it)
        r = revs[n]
        s = it.get("text") if isinstance(it, dict) else snippet(r["text"])
        if s and norm(s) not in norm(r["text"]):
            raise ValueError(f"stars: '{s}' is not a verbatim part of review {n}")
        if s:
            out.append((s, r["name"], r.get("verified")))
    return out


def l_stars(a, sd):
    """Social proof: a gold five-star row, 2-3 short verbatim snippets of real reviews with the customer's name, and the
    packshot. No rating numbers or review counts (the review data has none)."""
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", SAND)))
    d = ImageDraw.Draw(c)
    revs = review_snippets(a.get("reviews") or [])[:3]
    if len(revs) < 1:
        raise ValueError("stars: no usable review snippet")
    s = 54
    y = stars(d, W / 2 - (5 * s + 32) / 2, 66, s)
    fh = fit(d, a.get("headline") or "What our customers say", SERIF, a.get("hsize", 74), W - 140, 2)
    y = put(d, a.get("headline") or "What our customers say", fh, ESPRESSO, y + 36, W - 140, lh=1.0)
    py = H - 165
    fq, fn = SERIF(a.get("qsize", 44)), SANS(30, "SemiBold")

    def card_h(q):
        return 34 + put(d, "“" + q + "”", fq, INK, 0, W - 220, x=0, balance=False, dry=True) + air(fn) + sum(metrics(fn)) + 34
    while len(revs) > 1 and py - 40 - (y + 40 + sum(card_h(q) + 22 for q, _, _ in revs)) < a.get("min_photo", 300):
        revs = revs[:-1]          # a second / third card only when the packshot keeps its room
    yy = y + 40
    for q, name, verified in revs:
        h = card_h(q)
        card = note("box", (60, yy, W - 60, yy + h))
        d.rounded_rectangle([60, yy, W - 60, yy + h], radius=26, fill=WHITE)
        qb = put(d, "“" + q + "”", fq, INK, yy + 34, W - 220, x=110, balance=False, host=card)
        name_line(d, 110, qb + air(fn), name, verified, fn, host=card)
        yy += h + 22
    place_packshot(c, load(sd, a["photo"]), room((180, yy + 18, W - 180, py - 36), a.get("min_photo", 300)))
    pill(d, W, py, a.get("cta", "Shop now"))
    return c.convert("RGBA")


def l_checklist(a, sd):
    """Packshot + 3-5 ticked features (the product's own feature tags) + the offer pill above the CTA. A tall bag stands
    right of the list; a wide bag (Vintage) goes on top with the list centred under it."""
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    ticks = list(a["ticks"])[:5]
    if len(ticks) < 2:
        raise ValueError("checklist: needs 2-5 ticks")
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 84), W - 140, 2)
    y = put(d, a["headline"], fh, ESPRESSO, 66, W - 140, lh=1.0)
    if a.get("sub"):
        fs = SANS(40)
        y = put(d, a["sub"], fs, MUTED, y + air(fs, fh), W - 180, lh=1.3)
    py = H - 165
    bot = py - 44
    if a.get("offer"):
        oh = pill(d, W, 0, a["offer"], size=38, bold=True, dry=True)
        pill(d, W, py - 24 - oh, a["offer"], bg=RED, size=38, bold=True)
        bot = py - 24 - oh - 44
    im = load(sd, a["photo"])
    ft = SANS(a.get("tsize", 46), "SemiBold")       # (Julian: the small text a bit bigger)
    top = y + 56
    wide = packshot_aspect(im) > 1.2
    while True:          # 5 ticks only while they fit next to (tall bag) or under (wide bag) a full-size packshot
        if wide:
            lw = min(W - 160, max(width(d, t, ft) for t in ticks) + 2 * int(ft.size * 0.6) + int(ft.size * 0.55) + 4)
            th = tick_list(d, ticks, ft, 0, 0, lw, dry=True)
            short = bot - th - 48 - top < 300 * min(1.0, H / 1350)
        else:
            lw = int(W * 0.45) - 64
            th = tick_list(d, ticks, ft, 0, 0, lw, gap=int(ft.size * 1.0), dry=True)
            short = bot - top < th + 20
        if not short or len(ticks) <= 3:
            break
        ticks = ticks[:-1]
    if wide:
        place_packshot(c, im, room((90, top, W - 90, bot - th - 48), 300))
        tick_list(d, ticks, ft, (W - lw) / 2, bot - th, lw)
    else:                # the bag as big as its column allows, the ticks centred on it, the pair centred in the free
        room((0, top, 0, bot), th + 20, "ticks", scale=False)      # height (no empty band under the headline)
        x0, x1 = 64 + lw + 12, W - 20
        asp = packshot_aspect(im)
        ph = min(bot - top, (x1 - x0) / max(asp, 0.1))
        gap = int(ft.size * 1.0)
        if len(ticks) > 1 and th < 0.8 * ph:      # a short list next to a tall bag: the ticks spread over most of its
            gap = int(min(ft.size * 2.2, gap + (0.8 * ph - th) / (len(ticks) - 1)))   # height (no sparse band)
            th = tick_list(d, ticks, ft, 0, 0, lw, gap=gap, dry=True)
        bh = max(ph, th)
        y0 = top + max(0, (bot - top - bh) / 2)
        tick_list(d, ticks, ft, 64, y0 + (bh - th) / 2, lw, gap=gap)
        place_packshot(c, im, room((x0, y0 + (bh - ph) / 2, x1, y0 + (bh + ph) / 2), 300))
    pill(d, W, py, a.get("cta", "Shop now"), bg=ESPRESSO)
    return c.convert("RGBA")


# ---------------------------------------------------------------- sale-campaign layouts (gifts, bundle: campaign.py)
def gift_card(c, d, im, box, label, host=None):
    """A gift's photo as a framed card (rounded, soft shadow) in box with its label under it; returns the label's bottom."""
    fl = XB(26)
    lh = metrics(fl)[0] + int(fl.size * 0.5)
    x0, y0, x1, y1 = box
    im._card = True
    px0, py0, px1, py1 = place_packshot(c, im, (int(x0), int(y0), int(x1), int(y1 - lh - 16)), host=host)
    return put(d, label, fl, RED, py1 + 16, x1 - x0, cx=(x0 + x1) / 2, host=host)


def l_gifts(a, sd):
    """The sale's free gifts (campaign.py, the client's own offer): the kicker and headline, the bag's packshot large, beside it each
    gift as a framed photo card with its label ('FREE JEWELLERY BOX'), one ticked row per gift tier ('2 bags: a free mirrored
    jewellery box (worth $19.95)'), a small note ('Only bags count · while stocks last') and the CTA. Spec keys: photo, gifts
    [{src, label}], headline, kicker, rows, note, cta. Every word and number comes from the spec: nothing is added here."""
    W, H = a.get("size", [1080, 1350])
    gifts = list(a.get("gifts") or [])[:2]
    if not gifts:
        raise ValueError("gifts: needs the gift photos")
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    y = brand_mark(d, W, 54)
    if a.get("kicker"):
        y = put(d, [spaced(a["kicker"])], fit_font(d, spaced(a["kicker"]), XB, 28, W - 120, 18), RED, y + 30, W - 100)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 74), W - 140, 2, 46)
    y = put(d, a["headline"], fh, ESPRESSO, y + air(fh, k=0.45), W - 140, lh=1.0)
    py = H - 150
    fr, fn = SANS(32, "SemiBold"), SANS(26)
    rows, note_ = list(a.get("rows") or []), a.get("note")
    lw = W - 150
    nh = put(d, note_, fn, MUTED, 0, W - 160, lh=1.25, dry=True) if note_ else 0
    rh = tick_list(d, rows, fr, 0, 0, lw, gap=int(fr.size * 0.6), dry=True) if rows else 0
    bot_text = py - 34
    note_top = bot_text - nh
    rows_top = note_top - (24 if note_ else 0) - rh
    _, top, _, area_bot = room((60, y + 40, W - 60, rows_top - 40), 380)
    split = int(W * 0.56)
    place_packshot(c, load(sd, a["photo"]), (60, top, split - 10, area_bot))
    gh = int((area_bot - top - 24 * (len(gifts) - 1)) / len(gifts))
    for k, g in enumerate(gifts):
        g0 = top + k * (gh + 24)
        gift_card(c, d, load(sd, g["src"]), (split + 20, g0, W - 60, g0 + gh), g.get("label") or "FREE GIFT")
    if rows:
        tick_list(d, rows, fr, 75, rows_top, lw, gap=int(fr.size * 0.6))
    if note_:
        put(d, note_, fn, MUTED, note_top, W - 160, lh=1.25)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


def l_bundle(a, sd):
    """Buy 2 or 3 bags (the sale's bundle offer, campaign.py): two or three packshots side by side (other colours) on a calm tinted
    backdrop, the kicker, a serif headline ('One for you, one for her.'), the red pill ('60% OFF 2 OR 3 BAGS'), an optional sub
    ('+ free gifts while stocks last') and the CTA. Spec keys: photos [src, src(, src)], headline, kicker, pill, sub, cta."""
    W, H = a.get("size", [1080, 1350])
    ph = list(a.get("photos") or [])[:3]
    if len(ph) < 2:
        raise ValueError("bundle: needs 2-3 packshots")
    ims = [load(sd, p["src"] if isinstance(p, dict) else p) for p in ph]
    if not all(studio_white(im) and not collage(im) for im in ims):
        raise ValueError("bundle: needs packshots on a white studio backdrop")
    tint = tuple(a["tint"]) if a.get("tint") else studio_tint(bag_colour(ims[0]))
    c = studio_backdrop((W, H), tint, (W / 2, H * 0.52))
    d = ImageDraw.Draw(c)
    y = brand_mark(d, W, 54)
    if a.get("kicker"):
        y = put(d, [spaced(a["kicker"])], fit_font(d, spaced(a["kicker"]), XB, 28, W - 120, 18), RED, y + 30, W - 100)
    fh = fit(d, a["headline"], SERIF, a.get("hsize", 76), W - 140, 2, 46)
    y = put(d, a["headline"], fh, ESPRESSO, y + air(fh, k=0.45), W - 140, lh=1.0)
    py = H - 150
    fs = SANS(32)
    sh_ = put(d, a.get("sub"), fs, MUTED, 0, W - 180, lh=1.25, dry=True) if a.get("sub") else 0
    ph_ = pill(d, W, 0, a["pill"], size=38, bold=True, dry=True) if a.get("pill") else 0
    bot = py - 34
    sub_top = bot - sh_
    pill_top = sub_top - (22 if sh_ else 0) - ph_
    _, top, _, area_bot = room((60, y + 44, W - 60, pill_top - 44), 420)
    n = len(ims)
    cw = (W - 120) / n
    for k, im in enumerate(ims):          # the bags side by side, the middle one a little forward when there are three
        inset = 0 if n == 2 or k == 1 else 30
        place_packshot(c, im, (int(60 + k * cw + 8), top + inset, int(60 + (k + 1) * cw - 8), area_bot))
    if a.get("pill"):
        pill(d, W, pill_top, a["pill"], bg=RED, size=38, bold=True)
    if sh_:
        put(d, a["sub"], fs, MUTED, sub_top, W - 180, lh=1.25)
    pill(d, W, py, a.get("cta", "Shop now"), bg=ESPRESSO)
    return c.convert("RGBA")


# ---------------------------------------------------------------- Ad Library layouts (native, quotes, value)
def new_layouts():
    """The layouts modelled on the top-impression Ad Library statics, for make_batch's static cycle."""
    return ["native", "quotes", "value", "studio"]


def scene_layouts():
    """The layouts for an AI scene photo (a real handbag placed into a generated scene), in their own list: the static cycle's
    real-photo layouts (new_layouts) never pick them."""
    return ["scene", "scene_quote", "scene_price"]


def offer_text(a):
    """The offer as short text from the spec: pct -> '50% OFF', else the badge ({big, bottom} or a string); '' when none."""
    if a.get("pct"):
        if not 5 <= int(a["pct"]) <= 90:
            raise ValueError(f"pct {a['pct']} is not a real discount")
        return f"{int(a['pct'])}% OFF"
    b = a.get("badge")
    return " ".join(x for x in (b.get("big"), b.get("bottom")) if x) if isinstance(b, dict) else (b or "")


def money(s):
    """A price string as a number ('$119.95' -> 119.95); None when it has no number."""
    m = re.search(r"\d[\d,]*(?:\.\d+)?", s or "")
    return float(m.group().replace(",", "")) if m else None


def studio_white(im, band=0.06, lim=244):
    """True for a studio packshot: the border band of the photo is white all around (not a real photo)."""
    g = whiten(im).convert("L")
    g.thumbnail((200, 200))
    w, h = g.size
    b = max(1, int(min(w, h) * band))
    px = [g.getpixel((x, y)) for y in range(h) for x in range(w) if x < b or y < b or x >= w - b or y >= h - b]
    return sum(v >= lim for v in px) / max(len(px), 1) > 0.9


def collage(im, min_share=0.012, parts=4):
    """True for a product-page collage (a small bag in the middle ringed by round detail photos, or a grid): after the white backdrop is
    taken away it falls into `parts` or more separate pieces each at least min_share of the picture (a packshot is one piece, or two
    with its pouch). Such a photo is never a studio packshot, a video's closing shot or a static's hero."""
    import cv2
    import numpy as np
    g = np.asarray(whiten(im).convert("L").resize((240, 240)), dtype=np.uint8)
    m = cv2.dilate((g < 236).astype("uint8"), np.ones((5, 5), "uint8"))
    n, _, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    return sum(1 for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= min_share * 240 * 240) >= parts


_FACES = {}


def no_face(path, who, strict=True):
    """Raises when the face check finds a face. strict (default): new_product.count_faces(strict=True), the one lifestyle photos
    pass (DNN + every Haar hit). strict=False: the DNN check only, the one make_batch's QA runs on every finished PNG; the AI
    scene layouts use it because Haar fires on linen, leather and knit texture (4 of 9 face-free AI scenes failed the strict
    one). Silent when no detector is installed (make_batch's QA checks every PNG again and keeps a face out of Drive)."""
    if (path, strict) not in _FACES:
        try:
            if HERE not in sys.path:
                sys.path.insert(0, HERE)
            import new_product
            _FACES[(path, strict)] = new_product.count_faces(path, strict=strict)
        except Exception:  # noqa: BLE001
            _FACES[(path, strict)] = None
    if _FACES[(path, strict)]:
        raise ValueError(f"{who}: a face was found in the photo: never used")


def cover_photo(im, a, size, sharpen_over=1.25):
    """im cropped to the spec's `crop` [x0, y0, x1, y1] (fractions) and cover-fit to size around its `focus` [fx, fy]; a photo upscaled
    by more than sharpen_over (a phone photo, a small AI render) gets a little crispness back, a big one (2k) is just downscaled
    with LANCZOS."""
    W, H = size
    if a.get("crop"):
        x0, y0, x1, y1 = a["crop"]
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    ph = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=tuple(a.get("focus", [0.5, 0.5])))
    if max(W / im.width, H / im.height) > sharpen_over:          # an upscaled phone photo: a little crispness back
        ph = ph.filter(ImageFilter.UnsharpMask(radius=1.8, percent=55, threshold=3))
    return ph


def calm_of(ph):
    """calm(box) for photo ph: the busyness (edge strength) of a box in the photo's px, low = plain."""
    W, H = ph.size
    edge = ph.convert("L").resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.FIND_EDGES)
    return lambda box: ImageStat.Stat(edge.crop(tuple(int(v / 8) for v in box))).mean[0]  # noqa: E731  (low = plain)


def offer_pill(c, d, offer, calm, m=40):
    """The small red offer pill m px from the top and from the calmer of the two top corners of RGBA canvas c, with a soft shadow;
    a long badge text shrinks to 62% of the width."""
    W = c.width
    for psz in range(42, 23, -2):     # (Wouter 2026-11-04: the offer must be seen: a bigger pill than before, 34)
        f = XB(psz)
        if width(d, offer, f) + 3 * f.size <= 0.62 * W:
            break
    w, h = width(d, offer, f) + 3 * f.size, int(f.size * 2.4)
    x = min((m, W - m - w), key=lambda x: calm((x, m, x + w, m + h)))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x, m + 6, x + w, m + h + 6], radius=h / 2, fill=(0, 0, 0, 120))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    pill(d, W, m, offer, bg=RED, size=psz, cx=x + w / 2, bold=True)


def native_caption(c, d, text, calm, pad=70, ys=(0.66, 0.70, 0.74, 0.78, 0.82), target=0.72, low=None):
    """One caption in the look of the video captions (white Montserrat, dark outline, soft shadow) on RGBA canvas c, centred on the
    plainest (calm) of the heights ys (fractions of the canvas, the one nearest `target` preferred) in the lower third; low: the
    caption's bottom stays above this fraction. It stays one line only while big, then 2, then 3 lines down to 34 px."""
    W, H = c.size
    for n, sizes in ((1, range(66, 57, -2)), (2, range(64, 39, -2)), (3, range(46, 33, -2))):   # one line only while big
        for sz in sizes:
            f = XB(sz)
            ls = wrap(d, text, f, W - 2 * pad, True)
            if len(ls) <= n and max(width(d, x, f) for x in ls) <= W - 2 * pad:
                break
        else:
            continue
        break
    else:
        PROBLEMS.append("the caption does not fit three lines at 34 px")
    sw = max(3, round(f.size / 11))
    hb = put(d, ls, f, WHITE, 0, W, dry=True, stroke=sw)
    cands = [k * H for k in ys]
    if low:
        cands = [y for y in cands if y + hb / 2 <= low * H] or [low * H - hb / 2]
    cy = min(cands, key=lambda y: calm((pad, y - hb / 2, W - pad, y + hb / 2)) + 60 * abs(y / H - target))
    top = int(cy - hb / 2)
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    keep, TRACK[0] = TRACK[0], False                 # the shadow layer is not an element of the static
    put(ImageDraw.Draw(lay), ls, f, (0, 0, 0, 150), top + 5, W, cx=W / 2 + 3, stroke=sw + 2, stroke_fill=(0, 0, 0, 150))
    TRACK[0] = keep
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7)))
    put(d, ls, f, WHITE, top, W, stroke=sw)


def l_native(a, sd):
    """A phone-photo post: the real photo full bleed (cover-fit), nothing else but a small offer pill in the calmer top corner
    and one caption in the look of the video captions (white Montserrat, dark outline, soft shadow) in the lower third,
    where the photo is plainest. The spec's own words only; no sub, no CTA (the ad's button is the CTA)."""
    W, H = a.get("size", [1080, 1350])
    im = load(sd, a["photo"])
    if studio_white(im):
        raise ValueError("native: a studio packshot is not a real photo (needs a worn / lifestyle photo)")
    no_face(os.path.join(sd, a["photo"]), "native")
    text, offer = a.get("caption") or a.get("headline"), offer_text(a)
    if not (text or offer):
        raise ValueError("native: needs a caption (headline) or an offer")
    ph = cover_photo(im, a, (W, H))
    calm = calm_of(ph)
    c = ph.convert("RGBA")
    d = ImageDraw.Draw(c)
    if offer:
        offer_pill(c, d, offer, calm)
    if text:
        native_caption(c, d, text, calm)
    return c


STUDIO_DARK = (92, 74, 60)


def _mix(a, b, k):
    """a + (b - a) * k per channel (k = share of b)."""
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def _luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def bag_colour(im):
    """The product's own colour in a white-backdrop packshot: the median colour of its clearly non-white pixels (RGB), None when
    there are none."""
    import numpy as np
    t = trim_white(whiten(im))
    t.thumbnail((120, 120))
    a = np.asarray(t, dtype=int).reshape(-1, 3)
    a = a[(a.max(axis=1) < 215) | (a.max(axis=1) - a.min(axis=1) > 40)]
    if not len(a):
        return None
    a = a[np.argsort(a @ np.array([0.299, 0.587, 0.114]))]
    return tuple(int(v) for v in a[len(a) // 2])


def studio_tint(bag):
    """The calm backdrop colour for a bag of colour `bag`: its own hue, muted and very light (burgundy -> dusty rose, navy -> pale
    blue-grey); a black / grey / white bag gets a warm sand; a light bag (beige, apricot) a deeper one so it still stands out."""
    warm = (236, 229, 219)
    if bag is None:
        return warm
    mx, mn = max(bag), min(bag)
    if (mx - mn) / max(mx, 1) < 0.14:                                    # black, grey, white: warm neutral
        return warm
    c = _mix(bag, (_luma(bag),) * 3, 0.35)                                # muted
    tint = _mix(c, (250, 246, 240), 0.80)
    for k in range(1, 9):                                                  # a light bag: a deeper backdrop until it stands out
        if abs(_luma(tint) - _luma(bag)) >= 32:
            break
        tint = _mix(tint, STUDIO_DARK, 0.05 * k)
    return tuple(int(v) for v in tint)


def studio_backdrop(size, tint, centre):
    """The seamless backdrop: tint, a touch lighter at the top and deeper at the floor, a soft glow behind the product (centre)."""
    import numpy as np
    W, H = size
    y = np.linspace(0, 1, H)[:, None, None]
    t = np.array(tint, dtype=float)[None, None, :]
    top, bot = t + (255 - t) * 0.40, t * 0.93
    arr = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    glow = Image.new("L", size, 0)
    cx, cy = centre
    ImageDraw.Draw(glow).ellipse([cx - 0.55 * W, cy - 0.40 * H, cx + 0.55 * W, cy + 0.40 * H], fill=255)
    g = np.asarray(glow.filter(ImageFilter.GaussianBlur(0.16 * W)), dtype=float)[:, :, None] / 255.0
    arr = arr + (255 - arr) * 0.45 * g
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")


def place_studio(canvas, im, box, host=None):
    """The packshot (white backdrop) multiplied onto the tinted canvas like place_packshot, but the product's own pixels keep their
    colour: where a pixel is clearly the bag (dark or coloured) the backdrop's tint is divided out again, so only the soft white
    areas (backdrop, contact shadow) take the tint. Returns the placed box."""
    import numpy as np
    im = trim_white(whiten(im))
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / im.width, (y1 - y0) / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    px, py = x0 + ((x1 - x0) - im.width) // 2, y0 + ((y1 - y0) - im.height) // 2
    reg = np.asarray(canvas.crop((px, py, px + im.width, py + im.height)), dtype=float)
    a = np.asarray(im, dtype=float)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    chroma = a.max(axis=2) - a.min(axis=2)
    p = np.maximum(np.clip((120 - lum) / 50, 0, 1), np.clip((chroma - 22) / 30, 0, 1))[..., None]
    mult = reg * a / 255.0
    canvas.paste(Image.fromarray(np.clip(mult * (1 - p) + a * p, 0, 255).astype("uint8"), "RGB"), (px, py))
    if TRACK[0]:
        m = im.convert("L").point(lambda v: 255 if v < 226 else 0).filter(ImageFilter.MinFilter(5))
        note("photo", (px, py, px + im.width, py + im.height), host=host, mask=m)
    return (px, py, px + im.width, py + im.height)


def l_studio(a, sd):
    """The clean packshot static (the competitor look: one big photo, nearly no text): the white-backdrop packshot large on a calm
    seamless backdrop tinted from the bag's own colour (studio_tint) with a soft shadow under it, the small LIBRA CASES wordmark on
    top and under the bag at most ONE short serif line and ONE small red offer pill. No badge, no CTA button, no sub. The spec's own
    words only."""
    W, H = a.get("size", [1080, 1350])
    im = load(sd, a["photo"])
    if getattr(im, "_card", False) or not studio_white(im) or collage(im):
        raise ValueError("studio: needs a packshot on a white studio backdrop (one bag, not a collage of details)")
    tint = tuple(a["tint"]) if a.get("tint") else studio_tint(bag_colour(im))
    text, offer = a.get("caption") or a.get("headline"), offer_text(a)
    c = studio_backdrop((W, H), tint, (W / 2, H * 0.47))
    d = ImageDraw.Draw(c)
    ink = ESPRESSO
    top = brand_mark(d, W, a.get("top", 62), ink) + 28
    f = fit(d, text, SERIF, a.get("hsize", 70), W - 200, 1, 46) if text else None
    ph = (put(d, text, f, ink, 0, W - 200, lh=1.0, dry=True) if text else 0)
    pill_h = int(44 * 2.4) if offer else 0
    cta = a.get("cta")                                    # (a video's end card: a dark button under the offer, above Meta's bottom UI)
    cta_h = int(34 * 2.4) if cta else 0
    gap = 26
    block = ph + (gap if text and offer else 0) + pill_h + (gap if cta and (text or offer) else 0) + cta_h
    y_block = H - a.get("bottom", 84) - block
    area = room((60, top, W - 60, y_block - (46 if block else 20)), 560)
    keep, TRACK[0] = TRACK[0], False                    # (a dry run: where the bag lands, to put its floor shadow there first)
    bx0, by0, bx1, by1 = place_studio(c.copy(), load(sd, a["photo"]), area)
    TRACK[0] = keep
    sh = Image.new("L", (W, H), 255)                     # a soft contact shadow on the floor under the bag (on the backdrop, before it)
    ImageDraw.Draw(sh).ellipse([bx0 + 0.10 * (bx1 - bx0), by1 - 26, bx1 - 0.10 * (bx1 - bx0), by1 + 14], fill=196)
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    c = ImageChops.multiply(c, Image.merge("RGB", (sh, sh, sh)))
    place_studio(c, load(sd, a["photo"]), area)
    d = ImageDraw.Draw(c)
    y = y_block
    if text:
        y = put(d, text, f, ink, y, W - 200, lh=1.0) + gap
    if offer:
        y = pill(d, W, y, offer, bg=RED, size=42, bold=True) + gap       # (Wouter 2026-11-04: the offer seen at a glance)
    if cta:
        pill(d, W, y, cta, bg=ESPRESSO, size=34)
    return c.convert("RGBA")


def quote_items(a):
    """[(text, author, verified, stars)] for the quotes layout: the spec's 'quotes' [{text, author, verified?, stars?}] as passed
    (nothing is cut or rewritten), else 'reviews' (reviews.json numbers / {n, text}, verbatim-checked) like the stars layout."""
    out = [(q["text"], q.get("author"), q.get("verified", False), q.get("stars", True)) for q in a.get("quotes") or []
           if q.get("text")]
    if not out and a.get("reviews"):
        out = [(t, n, v, True) for t, n, v in review_snippets(a["reviews"])]
    return out[:2]


TAIL, TAIL_W = 36, 58        # a speech bubble's tail: its height and the width of its base


def bubble_size(d, q, fq, fn, max_w, pad=36):
    """(width, height, quote lines) of a speech-bubble card (without its tail): stars, the quote, '— Author'."""
    text, author, verified, stars_on = q
    ls = wrap(d, "“" + text.strip() + "”", fq, max_w - 2 * pad, True)
    nw = (width(d, "— " + author, fn) + (20 + width(d, "✓ Verified customer", SANS(28)) if verified else 0)) if author else 0
    w = max(max(width(d, x, fq) for x in ls), nw, 5 * 30 + 32 if stars_on else 0) + 2 * pad
    h = 30 + (30 + 16 if stars_on else 0) + put(d, ls, fq, INK, 0, max_w, x=0, lh=1.28, dry=True)
    h += (air(fn) + sum(metrics(fn))) if author else 0
    return int(w), int(h + 30), ls


def soft_card(c, d, x0, y0, w, h, box=None):
    """A white rounded card (x0, y0, w x h) with a soft shadow; returns its overlap-check group (box: the area it covers, e.g. with a tail)."""
    m = 90                                                  # (the blur needs room: a tight canvas leaves a visible edge)
    sh = Image.new("L", (w + 2 * m, h + 2 * m), 0)
    ImageDraw.Draw(sh).rounded_rectangle([m, m + 10, w + m, h + m + 10], radius=38, fill=70)
    c.paste((0, 0, 0), (x0 - m, y0 - m), sh.filter(ImageFilter.GaussianBlur(16)))
    host = note("box", box or (x0, y0, x0 + w, y0 + h))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=38, fill=WHITE)
    return host


def bubble(c, d, q, ls, fq, fn, x0, y0, w, h, tail_up, tail_x, lean, pad=36):
    """A white speech-bubble card at (x0, y0) of size w x h with a tail on its top (tail_up) or bottom edge from x = tail_x, its tip
    leaning `lean` px sideways (toward the product): soft shadow, gold stars, the quote, '— Author  ✓ Verified customer'."""
    text, author, verified, stars_on = q
    ty, ey = (y0 - TAIL, y0 + 2) if tail_up else (y0 + h + TAIL, y0 + h - 2)
    host = soft_card(c, d, x0, y0, w, h, (x0, min(y0, ty), x0 + w, max(y0 + h, ty)))
    d.polygon([(tail_x, ey), (tail_x + TAIL_W, ey), (tail_x + TAIL_W // 2 + lean, ty)], fill=WHITE)
    y = y0 + 30
    if stars_on:
        y = stars(d, x0 + pad, y, 30, host=host) + 16
    y = put(d, ls, fq, INK, y, w, x=x0 + pad, lh=1.28, host=host)
    if author:
        name_line(d, x0 + pad, y + air(fn), author, verified, fn, host=host)
    return host


def gift_tag(d, W, bottom, gift, dry=False):
    """'+ FREE ...' on a sand label whose bottom edge is at `bottom` (as in the offer layout); returns its top (dry: measure only)."""
    g = "+ " + re.sub(r"^\+\s*", "", gift).upper()
    fg = fit_font(d, g, XB, 34, W - 220, 22)
    asc = metrics(fg)[0]
    h, w = asc + int(fg.size * 1.15), width(d, g, fg) + 2 * fg.size
    gy = bottom - h
    if dry:
        return gy
    rb = note("label", (W / 2 - w / 2, gy, W / 2 + w / 2, gy + h), label=g)
    d.rounded_rectangle([W / 2 - w / 2, gy, W / 2 + w / 2, gy + h], radius=14, fill=SAND)
    d.text((W / 2, gy + h / 2 + asc / 2), g, font=fg, fill=ESPRESSO, anchor="ms", **FEAT)
    note("text", (W / 2 - w / 2 + fg.size, gy + h / 2 - asc / 2, W / 2 + w / 2 - fg.size, gy + h / 2 + asc / 2), host=rb,
         size=fg.size, label=g)
    return gy


def l_quotes(a, sd):
    """Social proof the way the top ads' copy reads: the packshot between two speech-bubble review cards (verbatim quote,
    author as in the review, e.g. 'Jenny H.'), the offer line and the CTA pill. Only quotes that were passed in are drawn: none =
    an error; one = one card. The quote text shrinks (to 30 px) before anything is cut: when two cards leave the packshot no room
    the second one is dropped (the shorter of the two stays)."""
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    qs = quote_items(a)
    if not qs:
        raise ValueError("quotes: no quote was passed in (none is ever made up)")
    offer = a.get("offer") or offer_text(a) or a.get("price") or ""
    gift, py = a.get("gift"), H - 165
    fo = fit_font(d, offer, XB, 60, W - 140, 34) if offer else None
    oh = (put(d, offer, fo, RED, 0, W - 140, dry=True) if offer else 0) + (1000 - gift_tag(d, W, 1000, gift, dry=True) + 18 if gift else 0)
    bot = py - 34 - oh - (58 if oh else 0)
    fn = SANS(30, "SemiBold")
    min_h = int(430 * min(1.0, H / 1350))
    head = a.get("headline")
    fh = fit(d, head, SERIF, 64, W - 140, 2) if head else None
    hh = (put(d, head, fh, ESPRESSO, 0, W - 140, lh=1.0, dry=True) + 30) if head else 0
    variants = [qs] + ([sorted(qs, key=lambda q: len(q[0]))[:1]] if len(qs) > 1 else [])

    def choose():
        """(cards, quote font, sizes, headline?, top, a_end, b_top) of the first fit that leaves the packshot min_h: the biggest
        quote text first, the headline dropped before the text shrinks, one card before text under 30 px."""
        for items in variants:
            for qsz in range(44, 29, -2):
                fq = SANS(qsz, "Medium")
                dims = [bubble_size(d, q, fq, fn, 880) for q in items]
                for wh in ((True, False) if head else (False,)):
                    top = 56 + (hh if wh else 0)
                    a_end = top + dims[0][1] + TAIL
                    b_top = bot - dims[1][1] - TAIL if len(items) > 1 else bot
                    if b_top - 18 - (a_end + 18) >= min_h:
                        return items, fq, dims, wh, top, a_end, b_top
        return None
    got = choose()
    if not got:                             # nothing leaves the photo its room: the smallest, the problem is recorded (room)
        fq = SANS(30, "Medium")
        items = variants[-1]
        dims = [bubble_size(d, q, fq, fn, 880) for q in items]
        got = items, fq, dims, False, 56, 56 + dims[0][1] + TAIL, bot
    items, fq, dims, with_head, top, a_end, b_top = got
    if with_head:
        put(d, head, fh, ESPRESSO, 56, W - 140, lh=1.0)
    ls = [dm[2] for dm in dims]
    def aim(x0, w):               # a tail's base x and lean: inside its card, its tip toward the packshot's middle
        tx = int(min(max(W / 2 - TAIL_W / 2 - 70, x0 + 60), x0 + w - 60 - TAIL_W))
        return tx, int(min(max((W / 2 - (tx + TAIL_W / 2)) * 0.4, -70), 70))
    tx, ln = aim(56, dims[0][0])
    bubble(c, d, items[0], ls[0], fq, fn, 56, top, dims[0][0], dims[0][1], False, tx, ln)
    photo = (90, a_end + 18, W - 90, b_top - 18)
    place_packshot(c, load(sd, a["photo"]), room(photo, 300))
    if len(items) > 1:
        bx = W - 56 - dims[1][0]
        tx, ln = aim(bx, dims[1][0])
        bubble(c, d, items[1], ls[1], fq, fn, bx, b_top + TAIL, dims[1][0], dims[1][1], True, tx, ln)
    y = py - 34 - oh
    if offer:
        y = put(d, offer, fo, RED, y, W - 140)
    if gift:
        gift_tag(d, W, py - 34, gift)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


def struck(d, x, base, text, f, fill=(150, 136, 124)):
    """A price with a strike line through its middle, left end at x on baseline `base`; returns its box."""
    bb = d.textbbox((x, base), text, font=f, anchor="ls", **FEAT)
    d.text((x, base), text, font=f, fill=fill, anchor="ls", **FEAT)
    mid = (bb[1] + bb[3]) / 2
    d.line([(bb[0] - 4, mid), (bb[2] + 4, mid)], fill=fill, width=max(3, f.size // 13))
    note("text", bb, size=f.size, label=text)
    return bb


def check_price(a, who="value"):
    """The price / was / pct of a spec must be true: a price or a pct, no was price without a price, was above price, and with a
    pct the price exactly pct % below was (+-2 points) -- else ValueError (the static is refused)."""
    price, was, off = a.get("price"), a.get("was"), offer_text(a)
    if not (price or off):
        raise ValueError(f"{who}: needs a price or a pct")
    if was and not price:
        raise ValueError(f"{who}: a was price without a price")
    if was and money(was) is not None and money(price) is not None:
        if money(was) <= money(price):
            raise ValueError(f"{who}: was {was} is not above {price}")
        if a.get("pct") and abs(100 * (1 - money(price) / money(was)) - int(a["pct"])) > 2:     # the tag must be true
            raise ValueError(f"{who}: {price} from {was} is not {a['pct']}% off")


def price_rows(d, W, y, price, was, off, psz, prev, dry, max_w=None):
    """The price block from y (what is above it ends in font `prev`): the red '50% OFF' tag and the struck was price on one row, the
    big price under it (price size psz, shrunk to max_w); with no price the % as a red plate. Returns (bottom, last font); dry:
    measure only."""
    max_w = max_w or W - 110
    if price:
        ft, fw, fp = XB(40), SANS(64), fit_font(d, price, BLACK, psz, max_w, 80)
        if off or was:                                           # tag and struck was price on one row
            tw, th = width(d, off, ft) + 1.4 * ft.size if off else 0, metrics(ft)[0] + ft.size
            ww, wh = width(d, was, fw) if was else 0, sum(metrics(fw))
            rh, top = max(th if off else 0, wh if was else 0), y + air(fp, prev, 0.3)
            if not dry:
                x = W / 2 - (tw + ww + (30 if off and was else 0)) / 2
                if off:
                    tag(d, x + tw / 2, top + (rh - th) / 2, off, RED, ft, kind="pill")
                    x += tw + 30
                if was:
                    struck(d, x, top + (rh - wh) / 2 + metrics(fw)[0], was, fw)
            y = top + rh
        top = y + air(fp, prev, 0.12 if (off or was) else 0.28) + int(0.1 * fp.size)        # ('$' rises above the caps)
        if was:
            top += int(0.25 * min(fw.size, fp.size))
        return put(d, price, fp, INK, top, W, lh=1.0, dry=dry), fp
    fp = fit_font(d, off, BLACK, int(psz * 0.95), W - 260, 70)      # no price: the % as a red plate
    ph_ = sum(metrics(fp)) + int(fp.size * 0.5)
    top = y + air(fp, prev, 0.3)
    pw = width(d, off, fp) + fp.size
    if not dry:
        pl = note("box", (W / 2 - pw / 2, top, W / 2 + pw / 2, top + ph_))
        d.rounded_rectangle([W / 2 - pw / 2, top, W / 2 + pw / 2, top + ph_], radius=int(fp.size * 0.3), fill=RED)
        put(d, off, fp, WHITE, top + int(fp.size * 0.25), W, host=pl)
    return top + ph_, fp


def l_value(a, sd):
    """Price-led, on the brand cream: the big real price with the was price struck through beside a red '50% OFF' tag; with no
    price a red plate with '50% OFF'. Then the packshot, an optional gift label and the CTA. Numbers come from the spec only."""
    W, H = a.get("size", [1080, 1350])
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    price, was, off = a.get("price"), a.get("was"), offer_text(a)
    check_price(a)
    py, gift = H - 170, a.get("gift")
    bot = gift_tag(d, W, py - 40, gift, dry=True) - 28 if gift else py - 40     # (the label itself is drawn last)
    fb = font("Inter.ttf", 26, "SemiBold")
    fs, sub, head, fh = SANS(36), a.get("sub"), a.get("headline"), None

    def stack(psz, dry):
        """Draws (or just measures) everything above the photo for a price size; returns the bottom."""
        y = put(d, ["L I B R A   C A S E S"], fb, ESPRESSO, 54, W, cx=W / 2, dry=dry)
        prev = fb
        if fh:
            y = put(d, head, fh, ESPRESSO, y + 34, W - 140, lh=1.0, dry=dry)
            prev = fh
        y, prev = price_rows(d, W, y, price, was, off, psz, prev, dry)
        if sub:
            y = put(d, sub, fs, MUTED, y + air(fs, prev, 0.5), W - 180, lh=1.3, dry=dry)
        return y
    opts = [(n, p) for n in (520, 440, 360) for p in range(240, 149, -10)] + [(340, p) for p in range(140, 109, -10)]
    for sub, head in ((a.get("sub"), a.get("headline")),) + (((None, a.get("headline")), (None, None)) if SCALE[0] < 0.8 else ()):
        fh = fit(d, head, SERIF, 70, W - 140, 2) if head else None       # (smaller type first; only then the optional lines go)
        psz = next((p for n, p in opts if bot - (stack(p, True) + 36) >= int(n * min(1.0, H / 1350))), None)   # the bag's room first
        if psz:
            break
    psz = psz or 110
    y = stack(psz, False)
    place_packshot(c, load(sd, a["photo"]), room((110, y + 36, W - 110, bot), 340))
    if gift:
        gift_tag(d, W, py - 40, gift)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


# ---------------------------------------------------------------- AI scene layouts (scene, scene_quote, scene_price)
SCENE_M = 64      # side margin of everything printed on a scene static (Meta feed: at least 64 px)
SCENE_LABEL = "Verified Buyer"


def scene_photo(a, sd, who):
    """The AI scene photo a['photo'] (4:5, 1792x2240 or 896x1120) as RGB. A missing photo is a ValueError, and so is a face: the
    DNN check (no_face strict=False; the photo was face-checked before it got here, this is the second look)."""
    if not a.get("photo"):
        raise ValueError(f"{who}: needs a photo")
    if not os.path.isfile(os.path.join(sd, a["photo"])):
        raise ValueError(f"{who}: photo {a['photo']} not found")
    im = load(sd, a["photo"])
    if not (a.get("ai") or {}).get("eye_ok"):     # (an AI still a person passed by eye after a false face alarm: ai_gen accept)
        no_face(os.path.join(sd, a["photo"]), who, strict=False)
    return im


def l_scene(a, sd):
    """l_native's calm look on an AI scene photo: the photo full bleed (cover-fit, 2k downscaled), one caption in the video caption
    look in the lower third (below the bag, which the scenes put mid-frame; `caption_y` [0.6-0.9] sets its height) and the small
    offer pill in the calmer top corner. Unlike native, a white / linen flat-lay is fine (no studio-packshot check). The spec's own
    words only; with no caption and no offer the photo stands alone."""
    W, H = a.get("size", [1080, 1350])
    im = scene_photo(a, sd, "scene")
    text, offer = a.get("caption") or a.get("headline"), offer_text(a)
    ph = cover_photo(im, a, (W, H), 1.0)
    calm = calm_of(ph)
    c = ph.convert("RGBA")
    d = ImageDraw.Draw(c)
    if offer:
        offer_pill(c, d, offer, calm, SCENE_M)
    if text:
        cy = a.get("caption_y")
        native_caption(c, d, text, calm, SCENE_M + 8, ys=(min(max(float(cy), 0.6), 0.9),) if cy else (0.74, 0.78, 0.82, 0.86, 0.88),
                       target=float(cy) if cy else 0.82, low=0.915)      # (nothing in the bottom 8%)
    return c


def l_scene_quote(a, sd):
    """The AI scene photo over the top ~64%, under it the brand cream with ONE verbatim review on a white card (gold stars, the quote,
    '— Author  ✓ Verified Buyer' only when the data says verified, all centred) and the CTA pill; the small offer pill sits in the
    photo's calmer top corner. The quote comes from `quotes` / `reviews` exactly as in the quotes layout (nothing is cut or reworded,
    none = an error). The photo gives up to 8% of its height before the quote text goes under 34 px."""
    W, H = a.get("size", [1080, 1350])
    qs = quote_items(a)[:1]
    if not qs:
        raise ValueError("scene_quote: no quote was passed in (none is ever made up)")
    im = scene_photo(a, sd, "scene_quote")
    text, author, verified, stars_on = qs[0]
    offer = a.get("offer") or offer_text(a)
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    py, fn, fv, cw, s = H - 165, SANS(30, "SemiBold"), SANS(28), W - 2 * SCENE_M, 34
    gap_top, gap_cta = 32, 44      # photo -> card, card -> CTA (the card is centred in what is left)

    def lines(fq):
        return wrap(d, "“" + text.strip() + "”", fq, cw - 2 * 40, True)

    def height(fq):                # stars, quote, name: the card's height
        return int(32 + (s + 18 if stars_on else 0) + put(d, lines(fq), fq, INK, 0, cw, cx=W / 2, lh=1.28, dry=True)
                   + ((air(fn) + sum(metrics(fn))) if author else 0) + 32)
    for share in (0.64, 0.60, 0.56):          # the photo gives room before the quote text goes under 34 px
        ph_h = int(H * share)
        free = py - gap_cta - (ph_h + gap_top)
        for qsz in range(44, 29, -2):
            fq = SANS(qsz, "Medium")
            ch = height(fq)
            if ch <= free:
                break
        if ch <= free and qsz >= 34:
            break
    if ch > free:
        PROBLEMS.append(f"only {free}px left for the review (want {ch})")
    ph = cover_photo(im, a, (W, ph_h), 1.0)
    top = ph.convert("RGBA")
    if offer:
        offer_pill(top, ImageDraw.Draw(top), offer, calm_of(ph), SCENE_M)
    c.paste(top.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(c)
    y0 = ph_h + gap_top + max(0, (free - ch) // 2)
    host = soft_card(c, d, SCENE_M, y0, cw, ch)
    y = y0 + 32
    if stars_on:
        y = stars(d, W / 2 - (5 * s + 32) / 2, y, s, host=host) + 18
    y = put(d, lines(fq), fq, INK, y, cw, cx=W / 2, lh=1.28, host=host)
    if author:
        nw = width(d, "— " + author, fn) + (20 + width(d, "✓ " + SCENE_LABEL, fv) if verified else 0)
        name_line(d, W / 2 - nw / 2, y + air(fn), author, verified, fn, host=host, label=SCENE_LABEL)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


def price_lockup(d, W, y, price, was, off, psz, max_w, dry=False):
    """The compact price block of scene_price from y (ink top): the big price with the red tag over the struck was price beside it,
    one row centred on the canvas (about a third lower than price_rows' two rows). Returns (bottom, ink height); dry: measure only."""
    for size in range(psz, 79, -4):                 # the biggest price at which price + tag / was price fit the width
        fp = BLACK(size)
        ft, fw = XB(max(26, int(fp.size * 0.27))), SANS(max(30, int(fp.size * 0.4)))
        th, wh = metrics(ft)[0] + ft.size, sum(metrics(fw))
        tw, ww = (width(d, off, ft) + 1.4 * ft.size) if off else 0, width(d, was, fw) if was else 0
        cw_, ch = max(tw, ww), (th if off else 0) + (wh if was else 0) + (int(fp.size * 0.14) if off and was else 0)
        pw, gap = width(d, price, fp), int(fp.size * 0.3) if cw_ else 0
        if pw + gap + cw_ <= max_w:
            break
    top0, bot0 = d.textbbox((0, 0), price, font=fp, anchor="ls", **FEAT)[1::2]       # (the price's own ink: '$' dips)
    h = max(bot0 - top0, ch)
    if not dry:
        x = W / 2 - (pw + gap + cw_) / 2
        base = y + (h - (bot0 - top0)) / 2 - top0
        d.text((x, base), price, font=fp, fill=INK, anchor="ls", **FEAT)
        note("text", d.textbbox((x, base), price, font=fp, anchor="ls", **FEAT), size=fp.size, label=price)
        cx, cy = x + pw + gap + cw_ / 2, y + (h - ch) / 2
        if off:
            tag(d, cx, cy, off, RED, ft, kind="pill")
            cy += th + int(fp.size * 0.14)
        if was:
            struck(d, cx - ww / 2, cy + metrics(fw)[0], was, fw)
    return y + h, h


def l_scene_price(a, sd):
    """The AI scene photo over the top ~70% (less when a gift label needs the room: down to 58%), under it on the brand cream the real
    price of the value layout in one compact row: the big price, beside it the red '50% OFF' tag over the struck was price; then an
    optional gift label and the CTA pill. The numbers are checked like value's (price / was / pct must agree within 2 points); with
    no price a red '50% OFF' plate. Numbers come from the spec only."""
    W, H = a.get("size", [1080, 1350])
    price, was, off, gift = a.get("price"), a.get("was"), offer_text(a), a.get("gift")
    check_price(a, "scene_price")
    im = scene_photo(a, sd, "scene_price")
    c = Image.new("RGB", (W, H), tuple(a.get("bg", CREAM)))
    d = ImageDraw.Draw(c)
    py, air_, mw = H - 170, 26, W - 2 * SCENE_M
    nxt = gift_tag(d, W, py - 40, gift, dry=True) if gift else py               # what follows the price: the gift label or the CTA
    fb = SANS(26)                                                                 # (its size only sets the air above the plate)

    def block(psz, dry=True, y=0):         # (bottom, ink height) of the price row, or of the plate with no price
        if price:
            return price_lockup(d, W, y, price, was, off, psz, mw, dry)
        end, fp = price_rows(d, W, y, price, was, off, psz, fb, dry, mw)
        lead = air(fp, fb, 0.3)
        return end, end - y - lead
    got = None
    for share in (0.70, 0.66, 0.62, 0.58):    # the biggest photo that leaves the price its room, then the biggest price
        for psz in range(150, 99, -10):
            if block(psz)[1] + 2 * air_ <= nxt - int(H * share):
                got = share, psz
                break
        if got:
            break
    share, psz = got or (0.58, 100)
    ph_h, ink = int(H * share), block(psz)[1]
    if not got:                                # nothing fits: the smallest, and the problem is recorded
        PROBLEMS.append(f"only {nxt - ph_h}px left for the price (want {ink + 2 * air_})")
    c.paste(cover_photo(im, a, (W, ph_h), 1.0), (0, 0))
    d = ImageDraw.Draw(c)
    y = ph_h + air_ + max(0, (nxt - ph_h - ink - 2 * air_) // 2)
    if price:
        block(psz, False, y)
    else:                                      # (price_rows' own leading air sits above the plate)
        end, fp = price_rows(d, W, 0, price, was, off, psz, fb, True, mw)
        price_rows(d, W, y - air(fp, fb, 0.3), price, was, off, psz, fb, False, mw)
    if gift:
        gift_tag(d, W, py - 40, gift)
    pill(d, W, py, a.get("cta", "Shop now"), bg=RED)
    return c.convert("RGBA")


def concept_crop_y(ph, h):
    """Where a window of h px (of a photo already scaled to the canvas width) keeps the most of what is in the picture: the edge energy of
    each row (a bag has edges, a plain wall or floor has none), the window that holds the most of it -> focus fy (0 = top, 1 = bottom)."""
    import numpy as np
    g = np.asarray(ph.convert("L"), dtype=float)
    row = np.abs(np.diff(g, axis=1)).sum(axis=1)[:-1] + np.abs(np.diff(g, axis=0)).sum(axis=1)
    if ph.height <= h:
        return 0.5
    cs = np.concatenate([[0.0], np.cumsum(row)])
    best = max(range(0, ph.height - h + 1), key=lambda y: cs[min(y + h, len(row))] - cs[min(y, len(row))])
    return best / (ph.height - h)


def l_concept(a, sd):
    """The studio-level concept static (owner 2026-10-21: "something studio-level: the bag, with some elements behind"): an AI scene photo
    of the real bag (ideas.py plans it, Higgsfield makes it from the real packshot, ai_gen gates it) with at most a small spaced kicker
    ('BLACK FRIDAY'), a serif headline, one sub-line and the red offer pill. style "band" (default): the photo above (or below, where:
    top) a calm footer in the photo's own edge colour (the brand cream when that edge is busy) that carries the words, so nothing is ever
    printed on the bag; the photo is cropped to the part that holds the picture (concept_crop_y). style "overlay": the words on a soft
    gradient scrim at the calmer end of the photo (`where`, `tone`). No words: the photo alone. Everything printed is the spec's own."""
    import numpy as np
    W, H = a.get("size", [1080, 1350])
    im = scene_photo(a, sd, "concept")
    head, kicker, sub, offer = a.get("headline"), a.get("kicker"), a.get("sub"), offer_text(a)
    if not (head or kicker or sub or offer):
        a["_geom"] = dict(mode="full")
        return cover_photo(im, a, (W, H), 1.0).convert("RGBA")
    M, gap = SCENE_M, 20
    c0 = Image.new("RGB", (W, H))
    d0 = ImageDraw.Draw(c0)
    fk, fs = SANS(26, "SemiBold"), SANS(30, "Medium")
    kt = spaced(kicker) if kicker else None
    fh = fit(d0, head, SERIF, a.get("hsize", 84), W - 2 * M, 2, 52) if head else None
    pill_h = int(42 * 2.4) if offer else 0
    parts = [x for x in (("k", put(d0, [kt], fk, WHITE, 0, W, dry=True)) if kt else None,
                         ("h", put(d0, head, fh, WHITE, 0, W - 2 * M, lh=1.0, dry=True)) if head else None,
                         ("s", put(d0, sub, fs, WHITE, 0, W - 2 * M, dry=True)) if sub else None,
                         ("p", pill_h) if offer else None) if x]
    block = sum(h for _, h in parts) + gap * (len(parts) - 1)
    where = a.get("where") or "bottom"
    if a.get("style") == "overlay":
        ph = cover_photo(im, a, (W, H), 1.0)
        c = ph.convert("RGBA")
        calm = calm_of(ph)
        where = a.get("where") or min(("top", "bottom"), key=lambda w: calm((0, 0, W, int(H * 0.30)) if w == "top" else (0, int(H * 0.70), W, H)))
        top_y = M + 24 if where == "top" else H - M - 20 - block
        lo, hi = (0, top_y + block + 90) if where == "top" else (top_y - 120, H)
        region = np.asarray(ph.convert("L").crop((0, max(lo, 0), W, min(hi, H))), dtype=float)
        tone = a.get("tone") or ("light" if region.mean() > 168 else "dark")
        ink, base = ((38, 30, 26), (250, 246, 240)) if tone == "light" else (WHITE, (22, 17, 14))
        ys = np.arange(H, dtype=float)[:, None]
        ramp = np.clip((ys - lo) / max(hi - lo, 1), 0, 1) if where == "bottom" else np.clip(1 - (ys - lo) / max(hi - lo, 1), 0, 1)
        scrim = Image.new("RGBA", (W, H), base + (0,))
        scrim.putalpha(Image.fromarray((ramp ** 1.5 * (0.80 if tone == "light" else 0.70) * 255 * np.ones((1, W))).astype("uint8")))
        c = Image.alpha_composite(c, scrim)
        y0 = top_y
        a["_geom"] = dict(mode="overlay")
    else:
        band = block + 2 * 40
        ph_h = H - band
        full = ImageOps.fit(im, (W, int(im.height * W / im.width)), Image.LANCZOS)
        fy = a.get("focus", [0.5, None])[1] if a.get("focus") else None
        fy = concept_crop_y(full, ph_h) if fy is None else fy
        ph = ImageOps.fit(im, (W, ph_h), Image.LANCZOS, centering=(0.5, fy))
        edge = np.asarray(ph.crop((0, 0, W, 16)) if where == "top" else ph.crop((0, ph_h - 16, W, ph_h)), dtype=float).reshape(-1, 3)
        col = tuple(int(v) for v in edge.mean(axis=0)) if edge.std(axis=0).mean() < 26 else (250, 246, 240)
        light = _luma(col) > 150
        ink = (38, 30, 26) if light else WHITE
        c = Image.new("RGBA", (W, H), col + (255,))
        c.paste(ph.convert("RGBA"), (0, band if where == "top" else 0))
        blend = Image.new("RGBA", (W, 70), col + (0,))              # (the photo's edge melts into the footer)
        ramp = np.linspace(255, 0, 70) if where == "top" else np.linspace(0, 255, 70)
        blend.putalpha(Image.fromarray((ramp[:, None] * np.ones((1, W))).astype("uint8")))
        c.alpha_composite(blend, (0, band if where == "top" else ph_h - 70))
        y0 = 40 if where == "top" else ph_h + 40
        tone = "light" if light else "dark"
        a["_geom"] = dict(mode="band", where=where, ph_h=ph_h, band=band, fy=fy, col=col)   # (render_motion: the photo part of it)
    d = ImageDraw.Draw(c)
    y = y0
    for kind, h in parts:
        if kind == "k":
            put(d, [kt], fk, GOLD if tone == "light" else (232, 205, 150), y, W)
        elif kind == "h":
            put(d, head, fh, ink, y, W - 2 * M, lh=1.0)
        elif kind == "s":
            put(d, sub, fs, ink, y, W - 2 * M)
        else:
            pill(d, W, y, offer, bg=RED, size=42, bold=True)
        y += h + gap
    return c


# ---------------------------------------------------------------- story statics (2026-11-04: "these are good but very basic and not top
# tier"): the anatomy of the DTC statics that keep running (docs/research/2026-11-story-statics.md): a hook that names the friction, the
# picture of the moment, one promise, visible proof (a verbatim review with stars), the offer stack and a small brand mark. Every word
# is the spec's own (the review verbatim from reviews.json); the photo is an AI story scene of the real bag or a real footage frame.
STORY_LOOKS = ("hook", "quote", "list", "versus", "stack")
DEEP = (30, 24, 21)                  # the list / versus panel


def scrim(c, top, bottom, alpha, colour=(14, 11, 9), rise=True):
    """A soft gradient over c from `top` to `bottom` (px): `alpha` (0-1) at the dark end; rise: dark at the bottom, else at the top."""
    import numpy as np
    W = c.width
    h = max(bottom - top, 1)
    ramp = np.linspace(0, 1, h) if rise else np.linspace(1, 0, h)
    a_ = (np.clip(ramp, 0, 1) ** 1.6 * alpha * 255)[:, None] * np.ones((1, W))
    lay = Image.new("RGBA", (W, h), colour + (0,))
    lay.putalpha(Image.fromarray(a_.astype("uint8")))
    c.alpha_composite(lay, (0, top))


def marked(c, d, text, f, x, top, max_w, fill, hl=(), mark=(232, 185, 70), mark_ink=INK, lh=1.08, host=None, dry=False):
    """Left-aligned headline from `top` (ink top) with the words in `hl` on a marker swipe (a rounded block of `mark` behind them,
    their ink in `mark_ink`): the highlighter look of the long-running hook statics. Returns the bottom (dry: measure only)."""
    lines = wrap(d, text, f, max_w, True)
    asc, desc = metrics(f)
    step = max(int(f.size * lh), asc + desc + int(f.size * 0.1))
    hl_ = {re.sub(r"\W", "", w).lower() for w in hl or ()}
    base, low, g = top + asc, top, next(_grp)
    for ln in lines:
        xx = x
        for w in ln.split(" ") if not dry else ():
            ww = width(d, w, f)
            on = re.sub(r"\W", "", w).lower() in hl_
            if on:
                pad = int(f.size * 0.12)
                d.rounded_rectangle([xx - pad, base - asc - pad * 0.6, xx + ww + pad, base + desc * 0.55 + pad * 0.4], radius=pad,
                                    fill=mark)
            d.text((xx, base), w, font=f, fill=mark_ink if on else fill, anchor="ls", **FEAT)
            xx += ww + width(d, " ", f)
        bb = d.textbbox((x, base), ln, font=f, anchor="ls", **FEAT)
        if not dry:
            note("text", bb, host=host, size=f.size, grp=g, label=ln)
        low = max(low, bb[3])
        base += step
    return low


def offer_sticker(c, cx, cy, r, a, angle=-10, host=None, side=None):
    """The round red offer sticker (pct: '50%' over 'OFF'; a badge's own words else) and, when the spec names a gift, a small dark tag
    '+ FREE POUCH WALLET' pinned under it. Returns the lowest y it covers."""
    pct, b_ = a.get("pct"), a.get("badge") if isinstance(a.get("badge"), dict) else {}
    if not pct and not b_.get("big"):
        return cy                            # (no offer: no sticker; nothing is made up)
    big, bottom = (f"{int(pct)}%", "OFF") if pct else (b_["big"], b_.get("bottom", ""))
    lay = Image.new("RGBA", (2 * r + 24, 2 * r + 24), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    o = 12
    dl.ellipse([o, o, o + 2 * r, o + 2 * r], fill=RED + (255,))
    dl.ellipse([o + 10, o + 10, o + 2 * r - 10, o + 2 * r - 10], outline=(255, 255, 255, 150), width=3)
    fb, fo = BLACK(int(r * 0.66 / SCALE[0])), BLACK(int(r * 0.34 / SCALE[0]))      # (the sticker keeps its size)
    dl.text((o + r, o + r * 0.92), big, font=fb, fill=WHITE, anchor="ms", **FEAT)
    if bottom:
        dl.text((o + r, o + r * 1.02), bottom, font=fo, fill=WHITE, anchor="mt", **FEAT)
    lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), mask=lay.split()[3])
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (int(cx - lay.width / 2 + 6), int(cy - lay.height / 2 + 10)))
    c.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    g = note("badge", (cx - r, cy - r, cx + r, cy + r), circle=(cx, cy, r), host=host, label=big)
    low = cy + r
    if a.get("gift"):
        d = ImageDraw.Draw(c)
        f = XB(26)
        t = "+ " + a["gift"].upper()
        w, h = width(d, t, f) + 2 * f.size, int(f.size * 2.1)
        x = min(max(cx - w / 2, EDGE), c.width - EDGE - w)
        if side == "right":                  # (pinned toward the edge: it never reaches into what sits beside the sticker)
            x = c.width - EDGE - 16 - w if cx + w / 2 > c.width - EDGE - 16 else cx - w / 2
        elif side == "left":
            x = EDGE + 16 if cx - w / 2 < EDGE + 16 else cx - w / 2
        y = cy + r * 0.78
        d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=INK)
        d.text((x + w / 2, y + h / 2), t, font=f, fill=WHITE, anchor="mm", **FEAT)
        note("pill", (x, y, x + w, y + h), host=g, label=t)     # (pinned onto the sticker: one piece with it)
        low = y + h
    return low


def story_review(a, max_chars=110):
    """(snippet, name, verified) of the spec's review: `review` (a reviews.json number) and an optional `review_text` (a verbatim part
    of it; else the best sentence: snippet()). None without one; a review_text that is not verbatim is a ValueError."""
    if not a.get("review"):
        return None
    if not a.get("review_text"):         # (the best short sentence of it: a panel's proof line holds about 70 characters)
        revs = {r_["n"]: r_ for r_ in json.load(open(os.path.join(HERE, "data", "reviews.json")))["reviews"]}
        t_ = snippet(revs[int(a["review"])]["text"], max_chars) or snippet(revs[int(a["review"])]["text"])
        item = dict(n=int(a["review"]), text=t_) if t_ else int(a["review"])
    else:
        item = dict(n=int(a["review"]), text=a["review_text"])
    got = review_snippets([item])
    return got[0] if got else None


def review_card(c, d, rv, x0, y0, w, size=32, dry=False):
    """A compact proof card at (x0, y0), w wide: gold stars, the verbatim snippet, '— Name  ✓ Verified Buyer'. Returns its bottom
    (dry: its height, nothing drawn)."""
    text, name, verified = rv
    fq, fn = SANS(size, "Medium"), SANS(int(size * 0.84), "SemiBold")
    pad, s = 30, int(size * 0.9)
    q = "“" + text.strip() + "”"
    qh = put(d, q, fq, INK, 0, w - 2 * pad, x=0, lh=1.24, dry=True)
    h = int(pad + s + 16 + qh + air(fn) + sum(metrics(fn)) + pad)
    if dry:
        return h
    host = soft_card(c, d, x0, y0, w, h)
    y = stars(d, x0 + pad, y0 + pad, s, host=host) + 16
    y = put(d, q, fq, INK, y, w - 2 * pad, x=x0 + pad, lh=1.24, host=host)
    name_line(d, x0 + pad, y + air(fn), name, verified, fn, host=host, label=SCENE_LABEL)
    return y0 + h


def proof_line(d, rv, x, y, max_w, ink, size=28):
    """One line of proof on a panel: stars, then the snippet and its author in `ink`. Returns the bottom."""
    text, name, _ = rv
    s = int(size * 0.95)
    stars(d, x, y, s)
    f = SANS(size, "Medium")
    t = f"“{text.strip()}” — {name}"
    while width(d, t, f) > max_w - (5 * s + 52) and f.size > 20:
        f = SANS(f.size - 2, "Medium")
    return max(put(d, [t], f, ink, y + (s - metrics(f)[0]) / 2, max_w, x=x + 5 * s + 52), y + s)


def them_half(ph, share=0.48):
    """The 'them' side of a versus photo (the scene puts an ordinary tote on the left, ai_gen STORY_COMPOSE): grey, a little green,
    soft and pixelated, so it reads as the worse bag at a glance; the right side (ours) is left as it is, with a soft seam."""
    import numpy as np
    W_, H_ = ph.size
    w = int(W_ * share)
    left = ph.crop((0, 0, w, H_)).convert("L").convert("RGB")
    left = Image.blend(left, Image.new("RGB", left.size, (118, 128, 108)), 0.22)
    left = left.resize((max(w // 3, 1), max(H_ // 3, 1)), Image.BILINEAR).resize((w, H_), Image.BILINEAR)   # (soft, low-res: still a tote)
    left = left.filter(ImageFilter.GaussianBlur(0.8))
    left = ImageEnhance.Brightness(left).enhance(0.86)
    out = ph.copy()
    mask = Image.fromarray((np.clip((w - np.arange(W_)) / 40.0, 0, 1)[None, :] * 255 * np.ones((H_, 1))).astype("uint8"))
    canvas = ph.copy()
    canvas.paste(left, (0, 0))
    out.paste(canvas, (0, 0), mask)
    return out


def l_story(a, sd):
    """A story static (ideas.py layout 'story'): `look` one of STORY_LOOKS on a photo of the moment (`photo`: the AI story scene or a
    real footage frame), always with the hook (`hook`, `highlight` words on a marker), the proof (`review` / `review_text`, verbatim),
    the offer sticker (`pct` / `badge`, `gift`) and the LIBRA CASES mark:
      hook    the photo full bleed, the hook big on a dark scrim at the top with `sub` (the answer) under it, the review card bottom
              left, the sticker in the calmer bottom corner
      quote   the photo full bleed, the customer's own words as the headline (Cormorant, a big gold quote mark) on a dark scrim at
              the bottom with stars and her name; `hook` (optional) as a kicker above; the sticker top right
      list    the photo over the top 55%, a deep panel with the hook and 3 numbered `points`, the proof line at the bottom
      versus  the photo over the top half with the hook on it, a cream panel: `them` vs `us` (default: the product's short name),
              `rows` [[them, us], ...] with crosses and ticks, the proof line
      stack   the photo over the top 54% with the hook on it, a cream panel: the % huge on the left, 'EVERYTHING YOU GET' and the
              `points` as ticks on the right, the proof line
    Nothing is drawn that the spec does not carry."""
    import numpy as np
    W, H = a.get("size", [1080, 1350])
    look = a.get("look") or "hook"
    if look not in STORY_LOOKS:
        raise ValueError(f"story: look {look!r} (one of {', '.join(STORY_LOOKS)})")
    im = scene_photo(a, sd, "story")
    rv = story_review(a, 110 if look in ("hook", "quote") else 64)
    hook, sub, kicker, hl = a.get("hook"), a.get("sub"), a.get("kicker"), a.get("highlight") or ()
    if look != "quote":
        hook = hook or a.get("headline")
    if look != "quote" and not hook:
        raise ValueError(f"story {look}: needs a hook")
    if look == "quote" and not rv:          # (the hook look's review card is optional since Julian 2026-11-05: "I would not put a review here")
        raise ValueError(f"story {look}: needs a review (reviews.json number)")
    M = SCENE_M
    fk = SANS(int(a.get("ksize", 24)), "SemiBold")     # (ksize: B072 QA 2026-12-16, the small kicker read as 8 px on a phone)

    def wordmark(d, y, ink, x=None):
        t = "L I B R A   C A S E S"
        put(d, [t], fk, ink, y, W, x=x if x is not None else W - M - width(d, t, fk))

    if look in ("hook", "quote"):
        ph = cover_photo(im, a, (W, H), 1.0)
        calm = calm_of(ph)
        c = ph.convert("RGBA")
        d = ImageDraw.Draw(c)
        if look == "hook":
            d0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
            fh = fit(d0, hook, XB, a.get("hsize", 78), W - 2 * M, 3, 54)
            fs = SANS(40, "SemiBold")
            hh = marked(None, d0, hook, fh, M, 0, W - 2 * M, WHITE, hl, dry=True)
            sh_ = put(d0, sub, fs, WHITE, 0, W - 2 * M, x=0, dry=True) if sub else 0
            top_h = M + 56 + hh + (air(fs, fh) + sh_ if sub else 0)
            scrim(c, 0, int(top_h + 260), 0.90, rise=False)
            if sub:                                    # (the answer line reads on a bright photo too: B042 S03 on a cream sweater)
                scrim(c, 0, int(top_h + 160), 0.8, rise=False)
            if kicker:
                put(d, [spaced(kicker)], fk, (232, 205, 150), M, W, x=M)
            wordmark(d, M, WHITE)
            y = marked(c, d, hook, fh, M, M + 56, W - 2 * M, WHITE, hl)
            if sub:
                put(d, sub, fs, (246, 238, 226), y + air(fs, fh), W - 2 * M, x=M)
            scrim(c, int(H * 0.60), H, 0.45)
            d = ImageDraw.Draw(c)
            r, cw = 108, int(W * 0.52)
            left = calm((0, int(H * 0.66), int(W * 0.6), H)) <= calm((int(W * 0.4), int(H * 0.66), W, H))   # (the card: the calmer side)
            ch = review_card(None, d0, rv, 0, 0, cw, dry=True) if rv else 0
            card_x = M if left else W - M - cw
            if rv:
                review_card(c, d, rv, card_x, H - M - ch, cw)
            if rv:
                sx, sy = (W - M - r - 14 if left else M + r + 14), H - M - ch + r * 0.2 - (40 if a.get("gift") else 0)
            else:                                  # (no review card: the sticker takes the calmer lower corner itself)
                sx, sy = (M + r + 14 if left else W - M - r - 14), H - M - r * 1.35 - (60 if a.get("gift") else 0)
            offer_sticker(c, sx, sy, r, a, angle=-10 if left else 10,
                          side="right" if (left == bool(rv)) else "left")
        else:
            text, name, verified = rv
            QSERIF = lambda z: font("CormorantGaramond.ttf", z, "Bold")  # noqa: E731
            d0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
            q = text.strip() + "”"
            for size in range(a.get("qsize", 76), 43, -4):          # the customer's words as big as 3-4 lines allow
                fq = QSERIF(size)
                qh = put(d0, q, fq, WHITE, 0, W - 2 * M, x=0, lh=1.06, dry=True)
                if qh <= H * 0.27:
                    break
            fn, s_, fm = SANS(30, "SemiBold"), 34, QSERIF(220)
            mb = d0.textbbox((0, 0), "“", font=fm, anchor="lt")
            mh = mb[3] - mb[1]
            row_y = H - M - s_                                        # stars + name, bottom up
            q_top = row_y - 30 - qh
            m_top = q_top - 22 - mh
            k_top = m_top - 44
            scrim(c, max(int((k_top if (kicker or hook) else m_top) - 300), 0), H, 0.92)
            scrim(c, 0, 240, 0.42, rise=False)       # (the brand mark and the sticker read on a bright photo too)
            d = ImageDraw.Draw(c)
            wordmark(d, M, WHITE, x=M)
            sxy = a.get("sticker_xy")                  # (B072 QA 2026-12-15: a spec can move the sticker off a bag's strap)
            offer_sticker(c, sxy[0] * W if sxy else W - M - 118, sxy[1] * H if sxy else M + 118, 108, a,
                          angle=-10 if sxy and sxy[0] < 0.5 else 10)
            small = kicker or hook                     # (the small spaced line over the customer's words)
            if small:
                put(d, [spaced(small)], fk, (232, 205, 150), k_top, W - 2 * M, x=M)
            d.text((M - 6 - mb[0], m_top - mb[1]), "“", font=fm, fill=(232, 185, 70), anchor="lt")
            note("mark", (M - 6, m_top, M - 6 + mb[2] - mb[0], m_top + mh), label="quote mark")
            put(d, q, fq, WHITE, q_top, W - 2 * M, x=M, lh=1.06)
            stars(d, M, row_y, s_)
            put(d, ["— " + name + ("   ✓ " + SCENE_LABEL if verified else "")], fn, (236, 228, 216), row_y + (s_ - metrics(fn)[0]) / 2,
                W, x=M + 5 * s_ + 56)
        return c

    # ---- the panel looks: the photo above, a panel with the story below
    share = {"list": 0.55, "versus": 0.50, "stack": 0.54}[look]
    if look in ("stack", "list") and (a.get("scene") or a.get("ai")):   # (a whole-bag scene needs the room; the panel keeps its words)
        share = {"stack": 0.70, "list": 0.64}[look]
    ph_h = int(H * share)
    if not a.get("focus"):                     # (the part of the photo that holds the picture: the bag, not the floor)
        full = ImageOps.fit(im, (W, int(im.height * W / im.width)), Image.LANCZOS)
        a = dict(a, focus=[0.5, concept_crop_y(full, ph_h)])
    ph = cover_photo(im, a, (W, ph_h), 1.0)
    if look in ("stack", "list") and (a.get("scene") or a.get("ai")):
        # (owner 2026-11-24 / B059 S04: 'the whole bag visible': an AI scene is a tall 4:5 picture of the whole bag; cropping it to
        #  the short photo band cut the bag's top and put the hook over it. The whole scene, scaled under the hook band, over a soft
        #  blurred copy of itself)
        d_ = ImageDraw.Draw(Image.new("RGB", (W, H)))
        band = 110
        if look == "stack":
            fh_ = fit(d_, hook, XB, a.get("hsize", 70), W - 2 * M, 2, 48)
            band = int(M + 52 + marked(None, d_, hook, fh_, M, 0, W - 2 * M, WHITE, hl, dry=True) + 24)
        ih = max(200, ph_h - band - 24)
        iw = min(W - 2 * M, int(im.width * ih / im.height))
        ih = int(im.height * iw / im.width)
        back = ph.filter(ImageFilter.GaussianBlur(28))
        back = Image.blend(back, Image.new(back.mode, back.size, (40, 34, 30) if back.mode == "RGB" else (40, 34, 30, 255)), 0.25)
        fg = im.convert(back.mode).resize((iw, ih), Image.LANCZOS)
        mask = Image.new("L", (iw, ih), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw - 1, ih - 1], radius=18, fill=255)
        back.paste(fg, ((W - iw) // 2, band + (ph_h - band - ih) // 2), mask.filter(ImageFilter.GaussianBlur(2)))
        ph = back
    if look == "versus" and (a.get("scene") or a.get("ai")) and a.get("them_look", True):
        ph = them_half(ph, float(a.get("them_share", 0.48)))   # (Julian 2026-11-05: 'them' = the old tote, grey, a bit green, low quality; 'us' = ours, warm)
    calm = calm_of(ph)
    dark = look == "list"
    bg = DEEP if dark else CREAM
    ink, soft = (WHITE, (226, 214, 198)) if dark else (INK, MUTED)
    c = Image.new("RGBA", (W, H), bg + (255,))
    top = ph.convert("RGBA")
    d0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
    if look in ("versus", "stack"):            # the hook on the photo (a dark scrim at its top)
        fh = fit(d0, hook, XB, a.get("hsize", 70), W - 2 * M, 2, 48)
        hh = marked(None, d0, hook, fh, M, 0, W - 2 * M, WHITE, hl, dry=True)
        scrim(top, 0, int(M + 52 + hh + 200), 0.82, rise=False)
    else:
        scrim(top, 0, 260, 0.45, rise=False)   # (the brand mark and the sticker read on a bright photo too)
    c.alpha_composite(top, (0, 0))
    blend = Image.new("RGBA", (W, 60), bg + (0,))                       # (the photo melts into the panel)
    blend.putalpha(Image.fromarray((np.linspace(0, 255, 60)[:, None] * np.ones((1, W))).astype("uint8")))
    c.alpha_composite(blend, (0, ph_h - 60))
    d = ImageDraw.Draw(c)
    right_calm = calm((W // 2, 0, W, ph_h // 2)) <= calm((0, 0, W // 2, ph_h // 2))
    if look == "list":                         # (the sticker in the photo's calmer top corner, the mark in the other)
        wordmark(d, M, WHITE, x=M if right_calm else None)
        sxy = a.get("sticker_xy")              # (a spec can move the sticker off a bag's strap)
        offer_sticker(c, sxy[0] * W if sxy else (W - M - 116 if right_calm else M + 116), sxy[1] * H if sxy else M + 116, 106, a,
                      angle=10 if right_calm else -10, side="right" if right_calm else "left")
    else:
        wordmark(d, M, WHITE)
    if kicker and look != "list":
        put(d, [spaced(kicker)], fk, (232, 205, 150), M, W, x=M)
    if look in ("versus", "stack"):
        marked(c, d, hook, fh, M, M + 52, W - 2 * M, WHITE, hl)
    y = ph_h + 36
    if look == "list":
        fh = fit(d0, hook, XB, a.get("hsize", 60), W - 2 * M, 2, 42)
        if kicker:
            put(d, [spaced(kicker)], fk, (232, 205, 150), y, W, x=M)
            y += 44
        y = marked(c, d, hook, fh, M, y, W - 2 * M, WHITE, hl) + air(SANS(36), fh) + 14
        fn_, ft = BLACK(54), SANS(36, "SemiBold")
        for k, p in enumerate(a.get("points") or [], 1):
            put(d, [str(k)], fn_, (232, 185, 70), y - 6, W, x=M, kind="mark")
            y = max(put(d, p, ft, ink, y + 8, W - 2 * M - 90, x=M + 76, lh=1.15), y + metrics(fn_)[0]) + 30
    elif look == "versus":
        rows = a.get("rows") or []
        them, us = a.get("them") or "Other bags", a.get("us") or a.get("product_short") or "Ours"
        cw = (W - 2 * M - 24) // 2
        fhd, ft = XB(32), SANS(40, "SemiBold")
        d.rounded_rectangle([M, y, M + cw, y + 72], radius=36, fill=(214, 204, 192))
        d.rounded_rectangle([M + cw + 24, y, W - M, y + 72], radius=36, fill=RED)
        d.text((M + cw / 2, y + 36), them.upper(), font=fhd, fill=MUTED, anchor="mm", **FEAT)
        d.text((M + cw + 24 + cw / 2, y + 36), us.upper(), font=fhd, fill=WHITE, anchor="mm", **FEAT)
        note("label", (M, y, W - M, y + 72), label="versus heads")
        y += 72 + 44
        for bad, good in rows:
            yl = tick_list(d, [bad], ft, M + 8, y, cw - 8, mark=cross, colour=MUTED)
            yr = tick_list(d, [good], ft, M + cw + 32, y, cw - 8, mark=lambda d_, cx, cy, r, host=None: tick(d_, cx, cy, r, bg=RED, host=host),
                           colour=INK)
            y = max(yl, yr) + 44
        offer_sticker(c, W - M - 104 if right_calm else M + 104, ph_h - 150, 100, a, angle=10 if right_calm else -10,
                      side="right" if right_calm else "left")
    else:                                      # stack: the % huge on the left, what you get on the right
        pct = a.get("pct")
        big = f"{int(pct)}%" if pct else (a.get("badge") or {}).get("big") or ""
        fb = BLACK(190)
        while width(d, big, fb) > W * 0.42 and fb.size > 100:
            fb = BLACK(fb.size - 6)
        bt = put(d, [big], fb, RED, y + 10, W, x=M)
        put(d, ["OFF"], BLACK(int(fb.size * 0.42)), INK, bt + 30, W, x=M + 6)
        x2 = int(M + W * 0.45)
        yy = put(d, [spaced("everything you get")], SANS(24, "SemiBold"), RED, y + 18, W, x=x2) + 26
        tick_list(d, a.get("points") or [], SANS(34, "SemiBold"), x2, yy, W - M - x2,
                  mark=lambda d_, cx, cy, r, host=None: tick(d_, cx, cy, r, bg=RED, host=host), colour=INK, gap=22)
    if rv:
        line_y = H - M - 34
        d.line([(M, line_y - 30), (W - M, line_y - 30)], fill=(soft if dark else (214, 204, 192)), width=2)
        proof_line(d, rv, M, line_y, W - 2 * M, soft)
    return c


def l_ad(a, sd):
    """An AI-designed ad (owner 2026-10-26; ideas.py layout 'ad', ai_gen.build_ad_prompt): Higgsfield made the whole picture, its words
    included, from the real packshot; ai_gen's gate read the words back and the agent looked at it. Shown as it is, fitted to 4:5:
    nothing is printed on it (its words are the sheet's own)."""
    W, H = a.get("size", [1080, 1350])
    im = scene_photo(a, sd, "ad")
    return ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")


def l_poster(a, sd):
    """A 2D poster static (owner 2026-12-08: no 3D / AI scenes): the real packshot cut out on a designed flat page, the type and
    the graphics doing the work. poster_statics.py has the looks."""
    import poster_statics
    return poster_statics.render(a, sd)


LAYOUTS = {k[2:]: v for k, v in globals().items() if k.startswith("l_")}

MOTION_FPS = 30


def _band_frame(base, fr, g):
    """One frame of a motion still: the rendered static with its photo part replaced by the clip's frame (the same crop and the
    same melt into the footer as l_concept), so the words, the footer and the pill stay exactly as they are."""
    W = base.width
    ph_h, band, where = g["ph_h"], g["band"], g["where"]
    ph = ImageOps.fit(fr, (W, ph_h), Image.LANCZOS, centering=(0.5, g["fy"] if g.get("fy") is not None else 0.5))
    c = base.convert("RGBA")
    c.paste(ph.convert("RGBA"), (0, band if where == "top" else 0))
    import numpy as np
    blend = Image.new("RGBA", (W, 70), tuple(g["col"]) + (0,))
    ramp = np.linspace(255, 0, 70) if where == "top" else np.linspace(0, 255, 70)
    blend.putalpha(Image.fromarray((ramp[:, None] * np.ones((1, W))).astype("uint8")))
    c.alpha_composite(blend, (0, band if where == "top" else ph_h - 70))
    return c.convert("RGB")


def render_motion(ad, sd, clip, dest, seconds=None):
    """A motion still (owner 2026-11-03): the concept static as a short silent loop. The static is rendered once (the words, the
    footer, the pill: our typography, never the AI's), then every frame of the AI clip (ai_gen: the same still as its first and last
    frame, so the loop has no seam) replaces its photo part. A concept static with no words: the clip full frame. Returns dest."""
    import shutil
    import subprocess
    import tempfile
    base = render(ad, sd)
    g = ad.get("_geom") or {}
    if g.get("mode") not in ("band", "full"):
        raise ValueError(f"motion: the concept look {g.get('mode')!r} has words over the photo: a motion still needs the footer look")
    W, H = base.size
    tmp = tempfile.mkdtemp(prefix="motion_")
    try:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", clip] + (["-t", f"{seconds:.2f}"] if seconds else []) + \
              ["-vf", f"fps={MOTION_FPS}", os.path.join(tmp, "%04d.png")]
        subprocess.run(cmd, check=True, capture_output=True)
        frames = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
        if len(frames) < MOTION_FPS:
            raise ValueError(f"motion: {clip} gave {len(frames)} frames (under 1 s)")
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(MOTION_FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                                "-pix_fmt", "yuv420p", "-movflags", "+faststart", dest], stdin=subprocess.PIPE)
        for f in frames:
            fr = Image.open(os.path.join(tmp, f)).convert("RGB")
            im = _band_frame(base, fr, g) if g["mode"] == "band" else ImageOps.fit(fr, (W, H), Image.LANCZOS, centering=(0.5, 0.5))
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise ValueError("motion: the encode failed")
        return dest
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


DOLLAR = re.compile(r"[$€£]\s?\d")


def pct_only(ad):
    """% only, never $ (Julian 2026-11-19 on B046 S15 / B050 S10: the media buyer's rule while prices move): every static drops its
    price and was price (the value layout then shows the % as its red plate); any other text with a $ figure is refused."""
    for k in ("price", "was"):          # (in place: the callers read what the layout writes back into the spec)
        ad.pop(k, None)
    for k, v in ad.items():
        for t in ([v] if isinstance(v, str) else v if isinstance(v, list) else []):
            if isinstance(t, str) and DOLLAR.search(t) and k not in ("photo", "name", "src"):
                raise ValueError(f"{ad.get('layout')}: '{k}' prints a price ({t!r}): % only, never $ (Julian 2026-11-19)")
    return ad


def render(ad, sd, tries=6):
    """The static as an RGB image, checked for overlaps and off-canvas elements; retried with 5% smaller type while
    anything collides. Raises LayoutError when the last attempt still does."""
    ad = pct_only(ad)
    TRACK[0] = True
    try:
        for k in range(tries):
            SCALE[0], CANVAS[0] = 0.95 ** k, (ad.get("size") or [1080, 1080 if ad["layout"] == "carousel" else 1350])[1]
            DRAWN.clear()
            PROBLEMS.clear()
            im = LAYOUTS[ad["layout"]](ad, sd)
            bad = PROBLEMS + collisions(*im.size)
            if not bad:
                if k:
                    print(f"{ad.get('name')}: type at {SCALE[0]:.0%} so nothing overlaps", file=sys.stderr)
                return im.convert("RGB")
        raise LayoutError("; ".join(list(dict.fromkeys(bad))[:4]))
    finally:
        SCALE[0], TRACK[0], CANVAS[0] = 1.0, False, 1350
        DRAWN.clear()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--only")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any static failed (default: report and go on)")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    MASKS.update(spec.get("masks", {}))
    CARD.update(spec.get("card_photos", []))
    CROPS.update(spec.get("crops", {}))
    sd = os.path.dirname(os.path.abspath(a.spec))
    os.makedirs(a.outdir, exist_ok=True)
    failed = []
    for ad in spec["ads"]:
        if a.only and not ad["name"].startswith(a.only):
            continue
        out = os.path.join(a.outdir, ad["name"] + ".png")
        try:
            im = render(ad, sd)
        except Exception as e:  # noqa: BLE001  one broken static never stops the batch; its PNG is missing -> QA flags it
            if os.path.exists(out):
                os.remove(out)           # no stale PNG from an earlier run in its place
            failed.append(ad["name"])
            print(f"FAILED {ad['name']}: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
            continue
        im.save(out, "PNG", optimize=True)
        print(out, im.size)
        mo = ad.get("motion")             # a motion still (ai_gen: its clip passed the gate): the same static as a short loop
        if mo and os.path.isfile(os.path.join(sd, mo["file"])):
            dest = os.path.join(a.outdir, ad["name"] + "_motion.mp4")
            try:
                render_motion(dict(ad), sd, os.path.join(sd, mo["file"]), dest, mo.get("seconds"))
                print(dest, "motion")
            except Exception as e:  # noqa: BLE001  the still static stands on its own; the motion version is left out
                if os.path.exists(dest):
                    os.remove(dest)
                print(f"FAILED {ad['name']}_motion: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
    if failed and a.strict:
        sys.exit(1)


if __name__ == "__main__":
    main()
