#!/usr/bin/env python3
"""The winner multiplier (owner 2026-12-23: "put in your winning ad, get many versions to test"): from ONE proven winning
video (a prepared RAW in clip_bank.json winner_raws) N versions (default 8) that each test ONE thing, at 0 Higgsfield credits.
The real creator's voice and body stay exactly as the client proved them (CLAUDE.md rule 6: nothing shortened); only the
first seconds, or the picture over some of her words, change.

  kinds of version (make_batch.py plan --pipeline winners --winners <key|ad name> --versions N; projects.expand builds them):
    cold     one of the RAW's cold opens (edit.cold_opens), up to 4: tests the HOOK LINE                 angle cold<type>
    opener   a real library scene (data/scene_openers.json: a woman from behind on a busy street, a bag set on a car seat
             ...) 1.5-3 s with its own sound low and a human hook line big in the top third, then the RAW from its top:
             tests a SCENE HOOK ("something happens, then the value": the owner's favourite, the Susan bump) angle opener<scene>
    proof    a spoken opening no cold version uses (the RAW's own first line first) + real library b-roll cut in over the
             creator's feature lines while her voice plays on (shotmatch: 'hidden pocket' -> a back-pocket moment): tests
             PROOF SHOTS                                                                                  angle proof<feature>
  Every version opens differently in its first 3 s: no two share the opening picture and line (cold versions take the
  cold opens, proof versions the spoken openings left, openers fill the rest with other scenes and lines).
  Default mix (n=8): 2 proof + 2 opener versions, the cold opens that leave a free spoken opening for the proof versions
  (up to 4), openers fill the rest. A RAW with burned-in captions gets no proof versions (b-roll would hide them).
  Picture rules: only usable, face-free, text-free, >=720p vertical library clips of the winner's product (clip_index.json);
  an opener's or a cutaway's clip appears once per project; openers and lines used in committed batches come last.

  python3 pipeline/multiplier.py show raw198_H5 [--versions 8] [--seed 1]     the versions it would make (JSON, no render)
"""
import argparse
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, "data")
OPENERS = os.path.join(DATA, "scene_openers.json")
INDEX = os.path.join(DATA, "clip_index.json")
AI_ASSETS = os.path.join(DATA, "ai_assets.json")
BANK = os.path.join(DATA, "clip_bank.json")
TRANS = os.path.join(DATA, "transcripts")
RECIPES = [os.path.join(HERE, "recipes", d) for d in ("daily", "winners")]
DEFAULT_VERSIONS = 8
N_PROOF, N_OPENER = 2, 2            # proof-cut and scene-opener versions in a project of 4+ versions
MAX_COLD = 4                        # cold-open versions at most (the rest test scenes and proof shots)
MAX_CUTS = 5                        # cutaways per proof version
MIN_CUTS = 2                        # a proof version needs at least this many
CUT_GAP = 3.0                       # RAW seconds of the creator on screen between two cutaways at least
OPENER_DUR = 2.4                    # default scene opener length (s; remix.OPENER_DUR clamps it to 1.5-3)
MAX_LINE_WORDS = 8                  # an opener's hook line: at most this many words (a human line, read in ~2 s)
AI_BELOW = 3                        # an opener whose tags have fewer real library clips than this may also use a usable AI
#                                     clip we already paid for (data/ai_assets.json), real footage always first (CLAUDE.md rule 1)
AI_SKIP_TAGS = {"face", "text", "presenter", "christmas", "tree", "snow", "gift"}   # (seasonal ones only when the opener asks)
FEATURE_TAGS = ("pocket", "inside", "packing", "search", "zip", "side_zip", "zip_hand", "snap", "closing", "strap", "lock",
                "pouch", "leather", "worn", "walking", "tie", "placed")   # what a cutaway may show for (shotmatch.WANT tags)


def load(p, default=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return default


def slug(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


# ---------------------------------------------------------------- the library
def library(product):
    """Clip rows (clip_index.json) a multiplier may show for `product`: usable, no face, no on-screen text, >= 720p,
    vertical (9:16 crops keep the bag), >= 2.5 s, not a winner's RAW or an agency export, the look the plan shows
    (make_batch.clip_ok for a two-look product)."""
    rows = load(INDEX, []) or []
    try:
        import make_batch
        ok = make_batch.clip_ok
    except Exception:  # noqa: BLE001
        ok = lambda r: True  # noqa: E731
    res = []
    for r in rows:
        try:
            w, h, D = int(r.get("width") or 0), int(r.get("height") or 0), float(r.get("duration") or 0)
        except (TypeError, ValueError):
            continue
        if (r.get("product") == product and r.get("usable") == "yes" and r.get("faces") == "none"
                and r.get("text") in (None, "", "none") and min(w, h) >= 720 and h >= w and D >= 2.5
                and not re.search(r"\bRAW\b|Concept \d|Creative Delivery|Kate Creatives", r.get("path") or "") and ok(r)):
            res.append(r)
    return res


def window(r, t, L):
    """Start (s) of an L-second window of clip r that shows its moment at t (the moment a little after the start), inside
    the clip (0.15 s spare at the end)."""
    D = float(r["duration"])
    return round(max(0.0, min(t - 0.35 * L, D - L - 0.15)), 2)


# ---------------------------------------------------------------- colour (owner 2026-12-23: no black bag in a brown-bag story)
FAMILY = {"brown": "brown", "tan": "brown", "cognac": "brown", "camel": "brown", "ginger": "brown", "choco": "brown",
          "chocolate": "brown", "chestnut": "brown", "caramel": "brown", "sienna": "brown", "mocha": "brown", "orange": "brown",
          "black": "black", "blue": "blue", "navy": "blue", "grey": "grey", "gray": "grey", "red": "red", "burgundy": "red",
          "wine": "red", "maroon": "red", "purple": "red", "beige": "beige", "cream": "beige", "nude": "beige", "apricot": "beige",
          "pink": "pink", "white": "white", "green": "green"}
_CW = "|".join(sorted(FAMILY, key=len, reverse=True))
BAG_COLOUR = re.compile(r"\b(%s)(?:[- ](?:and|&|/)[- ](%s))?\s+(?:[a-z]+\s+)?(?:bags?|bag's|hobos?|handbags?|purses?|pouch|leather|"
                        r"crossbody|totes?|sets?|wallets?)\b" % (_CW, _CW), re.I)
ANY_COLOUR = re.compile(r"\b(%s)\b" % _CW, re.I)
MIXED = {"mixed", "multi", "colours", "various"}


def families(text, anchored=True):
    """The colour families a text names: anchored = only a colour word before a bag word ('woman in red top, brown bag' ->
    {brown}); else any colour word (a clip_index colour field 'black/brown', a folder name 'Hobo Bag/Black - indoor')."""
    t = text or ""
    if anchored:
        return {FAMILY[w.lower()] for m in BAG_COLOUR.finditer(t) for w in m.groups() if w}
    if any(x in t.lower() for x in MIXED):
        return {"mixed"}
    return {FAMILY[m.group(1).lower()] for m in ANY_COLOUR.finditer(t)}


def winner_colour(e):
    """The colour families of a winner RAW's bag (clip_bank winner_raws[key].colour: 'brown', 'black', 'brown/black'); empty
    (no preference) when it has none or is 'mixed' (a RAW that shows several colours)."""
    f = families(str((e or {}).get("colour") or ""), anchored=False)
    return set() if "mixed" in f else f


def moment_colour(r, m=None):
    """The colour families a library moment shows: its own description first ('hand opens brown bag's side zip'), then the
    clip's colour field, then its folder words; an AI clip's colour / summary. Empty when nobody wrote one down."""
    for t, anch in (((m or {}).get("desc"), True), (r.get("colour"), False), (r.get("shows"), True), (r.get("path"), False)):
        f = families(t, anch) if t else set()
        if f:
            return f
    return set()


def colour_fit(fam, want):
    """2: the winner's colour; 1: no colour known (either side: allowed, not preferred); 0: a clearly different colour or a
    clip of several colours where the winner has one (never used)."""
    if not want:
        return 1
    if not fam:
        return 1
    if "mixed" in fam:
        return 0
    return 2 if fam <= want else 0


def colour_name(fam):
    return "/".join(sorted(fam)) if fam else "colour unknown"


# ---------------------------------------------------------------- scene openers
def load_openers():
    """data/scene_openers.json: [{id, scene, tags, lines, products, (dur), (desc)}] (a list, or {"openers": [...]}): valid
    entries only (tags and lines, each line at most MAX_LINE_WORDS words)."""
    d = load(OPENERS, [])
    d = d.get("openers") if isinstance(d, dict) else d
    res = []
    for o in d or []:
        if not isinstance(o, dict) or not o.get("tags") or not o.get("lines"):
            continue
        lines = [ln.strip() for ln in o["lines"] if isinstance(ln, str) and 0 < len(ln.split()) <= MAX_LINE_WORDS]
        if lines:
            res.append(dict(o, id=str(o.get("id") or o.get("scene") or len(res)), lines=lines,
                            products=o.get("products") or ["any"], tags=[str(t) for t in o["tags"]]))
    return res


RECENT_DAYS = 7                     # an opener clip a batch used in the last 7 days is taken again only when no other clip fits


def sent_openers(roots=None, today=None, days=RECENT_DAYS):
    """Scene openers already delivered (committed specs under pipeline/recipes/<kind>/<YYYY-MM-DD>/...): {'clips': {src},
    'recent': {src used in the last `days` days}, 'lines': {line}, 'scenes': {opener id: times}} so a new batch takes fresh
    ones first and a daily run never shows this week's opener clips again while another clip fits."""
    import datetime
    today = today or datetime.date.today()
    res = dict(clips=set(), recent=set(), lines=set(), scenes={})
    for root in roots or RECIPES:
        for dp, _, fs in os.walk(root):
            try:
                day = datetime.date.fromisoformat(os.path.relpath(dp, root).split(os.sep)[0])
            except ValueError:
                day = None
            for f in fs:
                if not f.endswith(".json"):
                    continue
                s = load(os.path.join(dp, f))
                op = s.get("opener") if isinstance(s, dict) else None
                if isinstance(op, dict) and op.get("src"):
                    res["clips"].add(str(op["src"]))
                    if day and 0 <= (today - day).days <= days:
                        res["recent"].add(str(op["src"]))
                    res["lines"].add((op.get("text") or "").strip().lower())
                    if op.get("scene"):
                        res["scenes"][op["scene"]] = res["scenes"].get(op["scene"], 0) + 1
    return res


_CTX, _OKL = {}, {}


def line_ok(line, product):
    """An opener's hook line passes compliance for this product (our words: no testimonial 'my bag', no invented number, no
    health / crime word ...) and the rulebook's hard hook rules (playbook_check.lint, role 'hook': its bans such as colons,
    'Watch ...', 'Unlike most ...', 4-14 words, something a picture can show or a proven formula). A line that fails is
    skipped, never shipped."""
    k = (line, product)
    if k not in _OKL:
        try:
            import compliance
            import playbook_check
            if product not in _CTX:
                _CTX[product] = compliance.context(product)
            bad = compliance.check([dict(where="scene opener", text=line, source="ours")], ctx=_CTX[product])
            bad = bad or playbook_check.lint([dict(where="scene opener", text=line, role="hook")], ctx=_CTX[product])[0]
            _OKL[k] = not bad
        except Exception:  # noqa: BLE001 - plan's own compliance check still reads every opener line
            _OKL[k] = True
    return _OKL[k]


def opener_clips(lib, op, colour=frozenset()):
    """[(score, row, t, colour fit)] library moments that show an opener's scene: a 'good' moment carrying all of its tags (and
    its 'desc' words, when the entry names them), never one of a clearly different colour than the winner's (colour_fit 0),
    the winner's colour first, then clips with their own sound (the opener plays it low)."""
    want = set(op["tags"])
    rx = re.compile(op["desc"], re.I) if op.get("desc") else None
    res = []
    for r in lib:
        best = None
        for m in r.get("moments") or []:
            if m.get("q", "good") != "good" or not want <= set(m.get("tags") or ()):
                continue
            if rx and not rx.search(m.get("desc") or ""):
                continue
            fit = colour_fit(moment_colour(r, m), colour)
            if not fit:
                continue
            sc = 2.0 * bool(r.get("audio")) + 0.5 * len(set(m.get("tags") or ()) & {"worn", "walking", "handheld", "placed"}) + \
                (0.5 if min(int(r["width"]), int(r["height"])) >= 2000 else 0) + 3.0 * (fit == 2)
            if best is None or sc > best[0]:
                best = (sc, r, float(m.get("t") or 0), fit)
        if best:
            res.append(best)
    return sorted(res, key=lambda x: -x[0])


def ai_clips(product):
    """Usable AI clips (data/ai_assets.json, kind 'clip', never a presenter) of `product` or of no product: rows shaped like the
    library's ({id: url, duration, tags, ai: asset id, shows}); their own sound is never played (AI audio: muted opener)."""
    d = load(AI_ASSETS, {}) or {}
    res = []
    for x in (d.get("assets") if isinstance(d, dict) else d) or []:
        if x.get("kind") != "clip" or not x.get("usable") or not str(x.get("url") or "").startswith("https://"):
            continue
        if x.get("product") not in (product, "none", None) or float(x.get("dur") or 0) < 2.0:
            continue
        res.append(dict(id=x["url"], duration=float(x["dur"]), tags=list(x.get("tags") or []), ai=x.get("id"),
                        review_tag=x.get("review_tag"), shows=(x.get("summary") or "").split(" | ")[0][:90],
                        colour=x.get("colour") or ""))
    return res


def ai_opener_clips(product, op, colour=frozenset()):
    """[(score, row, t, colour fit)] AI clips whose tags carry all of an opener's tags (none with a face, text or an unasked
    season, none of a clearly different colour)."""
    want = set(op["tags"])
    res = []
    for r in ai_clips(product):
        tg = set(r["tags"])
        fit = colour_fit(moment_colour(r), colour)
        if want <= tg and not (tg & AI_SKIP_TAGS - want) and fit:
            res.append((0.5 * len(tg & {"from_behind", "walking", "worn"}) + (1.0 if r.get("review_tag") else 0) + 3.0 * (fit == 2), r,
                        min(0.3 + OPENER_DUR * 0.35, r["duration"] / 2), fit))
    return sorted(res, key=lambda x: -x[0])


def pick_openers(product, n, seed=1, avoid_clips=(), sent=None, colour=frozenset(), avoid_lines=()):
    """Up to n scene openers for `product`: [{id, scene, src, start, dur, text, tags, audio, colour}], different scenes first
    (one line and one clip each), then more lines of the scenes that have clips; scenes and lines delivered in earlier
    batches last; never a clip in avoid_clips (this plan's other projects) and never one of a clearly different colour than
    the winner's (`colour`: its families); a clip a batch used in the last RECENT_DAYS days only when no other fits; the
    winner's colour before an unknown one. seed rotates which scene, clip and line come first."""
    if n <= 0:
        return [], []
    ops = [o for o in load_openers() if "any" in o["products"] or product in o["products"]]
    if not ops:
        return [], [f"no scene openers for {product} in {os.path.relpath(OPENERS, HERE)}: no opener versions"]
    sent = sent if sent is not None else sent_openers()
    lib = library(product)
    k = (seed - 1) % len(ops)
    ops = ops[k:] + ops[:k]
    ops.sort(key=lambda o: sent["scenes"].get(o["id"], 0))          # (stable: the seed's order among equally fresh scenes)
    used, lines_used, res, notes = set(avoid_clips), {x.lower() for x in avoid_lines}, [], []   # (avoid_lines: this plan's
    #                                                         other projects' opener lines: one plan never says one twice)
    for rnd in range(3):                                            # round 0: one per scene; then second lines / clips
        for o in ops:
            if len(res) >= n:
                break
            real = opener_clips(lib, o, colour)
            cands = [c for c in real if c[1]["id"] not in used]
            if not cands and len(real) < AI_BELOW:          # the library can't show this scene (enough): an AI clip we have
                cands = [c for c in ai_opener_clips(product, o, colour) if c[1]["id"] not in used]
            if not cands:
                if rnd == 0:
                    notes.append(f"scene opener {o['id']!r}: no usable face-free {product} clip shows {'+'.join(o['tags'])}")
                continue
            recent = sent.get("recent", set())
            cands = [c for c in cands if c[1]["id"] not in recent] or cands      # (this week's clips only when nothing else fits)
            best = max(c[3] for c in cands)
            cands = [c for c in cands if c[3] == best]                           # (the winner's colour before an unknown one)
            cands.sort(key=lambda c: (c[1]["id"] in sent["clips"], -c[0]))
            sc, r, t, _ = cands[(seed - 1 + rnd) % min(len(cands), 3)]
            lines = [ln for ln in o["lines"] if ln.lower() not in lines_used and line_ok(ln, product)]
            if not lines:
                if rnd == 0 and not [ln for ln in o["lines"] if line_ok(ln, product)]:
                    notes.append(f"scene opener {o['id']!r}: none of its lines passes compliance for {product}")
                continue
            j = (seed - 1 + rnd) % len(lines)
            lines = lines[j:] + lines[:j]
            lines.sort(key=lambda ln: ln.lower() in sent["lines"])
            line = lines[0]
            L = float(o.get("dur") or min(3.0, max(OPENER_DUR, 1.3 + 0.3 * len(line.split()))))
            L = min(L, float(r["duration"]) - 0.3)
            if L < 1.5:
                continue
            used.add(r["id"])
            lines_used.add(line.lower())
            mo = next((m for m in r.get("moments") or [] if abs(float(m.get("t") or 0) - t) < 0.01), None)
            res.append(dict(id=o["id"], scene=o.get("scene") or o["id"], src=r["id"], start=window(r, t, L), dur=round(L, 2),
                            text=line, tags=o["tags"], audio=bool(r.get("audio")) and not r.get("ai"),
                            colour=colour_name(moment_colour(r, mo)), recent=r["id"] in recent,
                            **({"ai": r["ai"]} if r.get("ai") else {}),
                            shows=r.get("shows") or next((m.get("desc") for m in r.get("moments") or []
                                                          if abs(float(m.get("t") or 0) - t) < 0.01), "")))
        if len(res) >= n:
            break
    return res, notes


# ---------------------------------------------------------------- proof cutaways
def transcript(key):
    import remix
    return remix._norm(load(os.path.join(TRANS, f"{key}_words.json"), []) or [])


def body_sentences(key, spec, R):
    """[(a, b, text, i0, i1)] the RAW sentences the body plays (inside one body piece), RAW seconds."""
    import remix
    import winner_prep
    ws = transcript(key)
    pieces = [p for p in remix.body_pieces(spec, R) if p != "REVIEWS"]
    res = []
    for i0, i1 in winner_prep.sentences(ws):
        a, b = ws[i0]["s"], ws[i1]["e"]
        if any(p0 - 0.05 <= a and b <= p1 + 0.05 for p0, p1 in pieces):
            res.append((a, b, winner_prep.text(ws, i0, i1), i0, i1))
    return res, ws


BAG_PART = re.compile(r"\b(?:zip\w*|snap\w*|clasp\w*|flap|buttons?|magnet\w*|bag|pocket\w*|it shut|close it|closes? the)\b", re.I)
STOP = set("that this with your they there their have from even when again never every made what about into just than then "
           "them more most mine yours because which while where would could should being been were here".split())


PROBLEM = re.compile(r"\b(?:ruin\w*|leak\w*|mess(?:y|ed)?|scratch\w*|lost|lose|losing|stolen|robbed|pickpocket\w*|dig(?:ging)?|"
                     r"couldn'?t find|can'?t find|somewhere at the bottom|at the bottom|bottomless|broke|broken|fell apart|"
                     r"falls? apart|ripped|torn|frayed|cheap|fakes?|worst|hate|regret|swallow\w*|tangled)\b", re.I)
FIX = re.compile(r"\b(?:never|no more|no longer|not anymore|won'?t|so (?:you|nothing|it)|instead|safe|stays?)\b", re.I)


def problem_line(text):
    """A line about a problem (the old bag: 'My lipstick could leak and ruin everything inside', 'it was somewhere at the
    bottom') that says no fix: real footage of OUR bag under it would show our bag with the problem. A fix line ('so you're
    never digging for your keys again') is fine."""
    return bool(PROBLEM.search(text or "")) and not FIX.search(text or "")


GENERIC = re.compile(r"\b(?:things?|stuff|items?|everything|anything|something|essentials)\b", re.I)


def slot_wants(text):
    """shotmatch.wants of a body sentence, restricted to what a cutaway can show (FEATURE_TAGS); 'closing' only when the
    sentence names a part of the bag ('so I'm closing my workshop' is no zip closing); generic nouns (things, stuff,
    everything) ask for nothing (a creator says them about anything)."""
    import shotmatch
    text = GENERIC.sub(" ", text or "")       # ('I don't recommend things lightly' asks for no packing shot)
    if not BAG_PART.search(text or ""):
        text = re.sub(r"\bclos\w*", " ", text or "", flags=re.I)
    return {t: w for t, w in shotmatch.wants(text).items() if t in FEATURE_TAGS}


def stem(w):
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[:-len(suf)]
    return w


OPPOSITE = [({"back"}, {"front", "inner", "inside"}), ({"front"}, {"back"}), ({"inside", "inner"}, {"back", "front"})]


def desc_bonus(text, desc, tags=()):
    """A moment whose description repeats the line's own words ('back' + 'pocket' for 'a hidden pocket in the back',
    'stitched' / 'stitching', 'keys') is the closer picture: +0.6 a word, at most 1.8; a description that names the other
    side ('front pocket' under 'in the back') -1.5; the pouch standing in for the bag (the line names no pouch / wallet) -1."""
    lw = {stem(w) for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) >= 4 and w not in STOP}
    dw = {stem(w) for w in re.findall(r"[a-z]+", (desc or "").lower())}
    b = min(0.6 * len(lw & dw), 1.8)
    raw_l, raw_d = set(re.findall(r"[a-z]+", (text or "").lower())), set(re.findall(r"[a-z]+", (desc or "").lower()))
    if any(x & raw_l and y & raw_d and not x & raw_d for x, y in OPPOSITE):
        b -= 1.5
    if "pouch" in tags and not re.search(r"pouch|wallet", text or "", re.I):
        b -= 1.0
    return b


def trigger(ws, i0, i1, want):
    """Index of the first word of a sentence that asks for one of the wanted tags ('hidden' in 'a hidden pocket')."""
    import shotmatch
    for i in range(i0, i1 + 1):
        ph = " ".join(w["w"] for w in ws[i:min(i + 3, i1 + 1)])
        hit = shotmatch.wants(ph)
        if set(hit) & set(want) and set(shotmatch.wants(ws[i]["w"] + " " + (ws[i + 1]["w"] if i < i1 else ""))) & set(want):
            return i
    return i0


def cut_slots(key, spec, R):
    """Where proof shots can go: [{at, dur, text, want, specific}] one per body sentence that names a feature the footage
    shows (shotmatch.wants weight >= 3; never a problem line about another bag), from the word that names it to the sentence end
    (CUT 1.2-3 s), clear of the offer and end cards (remix.cutaway_list's rules), in RAW seconds."""
    import remix
    import shotmatch
    sents, ws = body_sentences(key, spec, R)
    res = []
    for a, b, text, i0, i1 in sents:
        if problem_line(text):
            continue
        want = slot_wants(text)
        if not want or max(want.values()) < 3:    # (a feature the footage proves; a mood / place word is no proof shot)
            continue
        i = trigger(ws, i0, i1, want)
        at = max(a, ws[i]["s"] - 0.1)
        nxt = ws[i1 + 1]["s"] if i1 + 1 < len(ws) else R
        end = min(b + 0.15, nxt - 0.05, at + remix.CUT_DUR[1])
        if end - at < remix.CUT_DUR[0]:
            at = max(a - 0.05, end - remix.CUT_DUR[0])
        if end - at < remix.CUT_DUR[0]:
            continue
        res.append(dict(at=round(at, 2), dur=round(end - at, 2), text=text, want=want,
                        specific=sorted(t for t, w in want.items() if w >= shotmatch.SPECIFIC)))
    ok = remix.cutaway_list(dict(spec, cutaways=[dict(s, src="x") for s in res]), ws, R, quiet=True)
    keep = {(c["at"], c["dur"]) for c in ok}
    return [s for s in res if (s["at"], min(max(s["dur"], remix.CUT_DUR[0]), remix.CUT_DUR[1])) in keep]


def moment_options(lib, slot, colour=frozenset()):
    """[(score, row, t, tags, colour fit)] library moments that show what a slot's words ask for (shotmatch.score; a specific
    want must be answered), never one of a clearly different colour than the winner's, the winner's colour first."""
    import shotmatch
    res = []
    for r in lib:
        best = None
        for m in r.get("moments") or []:
            if m.get("q", "good") != "good":
                continue
            tg = set(m.get("tags") or ()) | shotmatch.desc_tags(m.get("desc"))
            if slot["specific"] and not shotmatch.answers(tg, {t: slot["want"][t] for t in slot["specific"]}):
                continue
            sc = shotmatch.score(tg, slot["want"], "good")
            if sc <= 0 or float(r["duration"]) < slot["dur"] + 0.3:
                continue
            fit = colour_fit(moment_colour(r, m), colour)
            if not fit:
                continue
            sc += desc_bonus(slot["text"], m.get("desc"), tg) + 2.0 * (fit == 2)
            if best is None or sc > best[0]:
                best = (sc + (0.3 if min(int(r["width"]), int(r["height"])) >= 2000 else 0), r, float(m.get("t") or 0), sorted(tg), fit)
        if best:
            res.append(best)
    return sorted(res, key=lambda x: -x[0])


def proof_sets(key, spec, product, k, seed=1, avoid_clips=(), R=None, colour=frozenset()):
    """k sets of cutaways for proof versions ([[{at, dur, src, start, why, shows}]]): the best slots (specific features
    first), at most MAX_CUTS a version with CUT_GAP s of the creator between two; each set its own clips (no clip twice in a
    project), the seed rotating which of the good moments each set takes."""
    if k <= 0 or spec.get("burned_captions"):
        return []
    R = R or float(((load(BANK, {}) or {}).get("winner_raws", {}).get(key) or {}).get("dur") or 9999)
    slots = cut_slots(key, spec, R)
    lib = library(product)
    opts = {i: moment_options(lib, s, colour) for i, s in enumerate(slots)}
    order = sorted(range(len(slots)), key=lambda i: (-len(slots[i]["specific"]), -max(slots[i]["want"].values()), slots[i]["at"]))
    used, sets = set(avoid_clips), []
    for j in range(k):
        cur, taken = [], []
        for i in order:
            if len(cur) >= MAX_CUTS:
                break
            s = slots[i]
            if any(abs(s["at"] - x["at"]) < CUT_GAP + x["dur"] for x in cur):
                continue
            cands = [o for o in opts[i] if o[1]["id"] not in used and o[1]["id"] not in taken]
            if not cands:
                continue
            cands = [o for o in cands if o[4] == max(x[4] for x in cands)][:4]   # (the winner's colour before an unknown one)
            sc, r, t, tg, _ = cands[(seed - 1 + j) % len(cands)] if j else cands[(seed - 1) % min(len(cands), 2)]
            taken.append(r["id"])
            mo = next((m for m in r.get("moments") or [] if abs(float(m.get("t") or 0) - t) < 0.01), None)
            cur.append(dict(at=s["at"], dur=s["dur"], src=r["id"], start=window(r, t, s["dur"]), colour=colour_name(moment_colour(r, mo)),
                            why=s["text"][:80], shows="/".join(t_ for t_ in tg if t_ in s["want"]) or "/".join(tg[:3])))
        if len(cur) < MIN_CUTS:
            break
        used.update(taken)
        sets.append(sorted(cur, key=lambda x: x["at"]))
    return sets


# ---------------------------------------------------------------- versions
def raw_top_label(text):
    """An on-screen label from the RAW's first line when its first clause is short ('Before you click buy, let me ...' ->
    'BEFORE YOU CLICK BUY'); '' (no label: the creator's own opening as the winner ran it) when it is longer than 5 words
    (a cut phrase like 'THIS IS THE MOST' reads wrong)."""
    first = re.split(r"[,.!?;:]", text or "", maxsplit=1)[0].split()
    return re.sub(r"[^A-Z0-9%' ]", "", " ".join(first).upper()).strip() if 2 <= len(first) <= 5 else ""


def versions(key, spec, n=DEFAULT_VERSIONS, seed=1, product=None, h1=None, sent=None, avoid=(), opener_sent=None, avoid_lines=()):
    """The N versions of one winner project: {versions: [{kind, angle, label, text, type, cold_open, opener, cutaways,
    tests, colours}], warnings}. h1: the planned spec's cold open (range), kept as H1 when it is one of the cold opens. avoid:
    opener / cutaway clips this plan's earlier projects use (never an opener clip twice in one plan). The clips are of the
    winner's bag colour (winner_raws[key].colour) or of no known colour, never of another one."""
    import projects
    e = (load(BANK, {}) or {}).get("winner_raws", {}).get(key) or {}
    product = product or e.get("product") or "Hobo Bag"
    R = float(e.get("dur") or 9999)
    warnings = []
    colour = winner_colour(e)
    if not colour:
        warnings.append(f"{key}: winner_raws has no single bag colour ({e.get('colour') or 'none'}): its cutaways and openers "
                        f"may show any colour")
    opts = projects.cold_open_options(key, spec)
    sent = projects.sent_openings() if sent is None else sent
    before = lambda o: any(projects.same_opening(o["range"], r) for r, _, _ in sent.get(key, []))  # noqa: E731
    spoken, seen = [], []
    for o in opts:                     # real spoken openings only (a text-hook variant opens like its twin: never here)
        if o.get("variant") or not o.get("range") or any(projects.overlap(o["range"], x) > projects.OVERLAP for x in seen):
            continue
        spoken.append(o)
        seen.append(o["range"])
    i1 = next((i for i, o in enumerate(spoken) if h1 and o["range"] == list(h1)), None)
    if i1 is None and spoken:
        i1 = (seed - 1) % len(spoken)
    if spoken:
        rest = spoken[i1 + 1:] + spoken[:i1]
        rest.sort(key=lambda o: (bool(o.get("medical")), before(o)))     # a medical story opening last; fresh ones first
        spoken = [spoken[i1]] + rest
    top_line = projects.raw_first_line(key, spec)
    top = dict(range=None, label=raw_top_label(top_line), text=top_line, type=projects.classify(top_line)) if top_line else None
    burned = bool(spec.get("burned_captions"))
    want_proof = 0 if burned or n < 4 else min(N_PROOF, n)
    want_open = 0 if n < 3 else N_OPENER
    psets = proof_sets(key, spec, product, want_proof, seed, R=R, colour=colour) if want_proof else []
    if want_proof and len(psets) < want_proof:
        warnings.append(f"{key}: {len(psets)} proof version(s) of {want_proof}: the body names too few things the {product} "
                        f"footage shows (shotmatch) or the clips ran out")
    if burned:
        warnings.append(f"{key}: the RAW has burned-in captions: no proof versions (b-roll would hide them mid-sentence)")
    n_proof = len(psets)
    proof_open = ([top] if top else []) + spoken[::-1]       # the RAW's own first line first, then the last cold opens
    proof_open = proof_open[:n_proof]
    taken = [o for o in proof_open if o.get("range")]
    n_cold = max(0, min(MAX_COLD, len([o for o in spoken if o not in taken]), n - n_proof - min(want_open, n)))
    if spoken and n_cold == 0 and n >= 1:
        n_cold = 1
    cold = [o for o in spoken if o not in taken][:n_cold]
    gone = [o for o in cold[1:] if before(o)]        # a cold open an earlier batch delivered would be that ad again (only its
    if gone:                                         # offer / end card differ): H1 keeps the planned one, scene openers fill in
        cold = [o for o in cold if o is cold[0] or not before(o)]
        warnings.append(f"{key}: cold open(s) {', '.join(repr(o['label']) for o in gone)} went out in an earlier batch "
                        f"(pipeline/recipes): scene openers instead")
    ops, notes = pick_openers(product, max(n - len(cold) - n_proof, 0), seed, {c["src"] for s in psets for c in s} | set(avoid),
                              sent=opener_sent, colour=colour, avoid_lines=avoid_lines)
    if any(x.get("recent") for x in ops):
        warnings.append(f"{key}: opener clip(s) a batch of the last {RECENT_DAYS} days used: "
                        f"{', '.join(x['id'] for x in ops if x.get('recent'))} (no other clip fits)")
    warnings += notes
    out = []
    for o in cold:
        out.append(dict(kind="cold", angle="cold" + slug(o["type"]), label=o["label"], text=o["text"], type=o["type"],
                        cold_open=o["range"], opener=None, cutaways=None, tests=f"hook line: cold open {o['label']!r}",
                        **({"medical": True} if o.get("medical") else {})))
    for x in ops:
        out.append(dict(kind="opener", angle="opener" + slug(x["id"]), label=x["text"], text=top_line,
                        type="scene", cold_open=None, cutaways=None,
                        tests=f"scene hook: {x['id']} ({x['colour']}; {'AI scene clip ' + str(x['ai'])[:8] + ': ' if x.get('ai') else ''}{x['shows'][:50]})",
                        colours=[x["colour"]],
                        opener={k: x[k] for k in ("src", "start", "dur", "text")} | {"scene": x["id"]} |
                        ({"ai": x["ai"], "mute": True} if x.get("ai") else {})))
    for o, cs in zip(proof_open, psets):
        tags_ = [t for c in cs for t in c["shows"].split("/")]
        feat = min(tags_, key=lambda t: FEATURE_TAGS.index(t) if t in FEATURE_TAGS else 99) if tags_ else "broll"
        out.append(dict(kind="proof", angle="proof" + slug(feat), label=o["label"], text=o["text"], type=o["type"],
                        clips=[c["src"][:10] for c in cs],
                        cold_open=o.get("range"), opener=None, tests=f"proof shots: {len(cs)} cutaways ({', '.join(sorted({c['colour'] for c in cs}))}) over " +
                        ", ".join(sorted({c['shows'].split('/')[0] for c in cs})), colours=[c["colour"] for c in cs],
                        cutaways=[{k: c[k] for k in ("at", "dur", "src", "start")} for c in cs]))
    if len(out) < n:
        warnings.append(f"{key}: {len(out)} versions of {n} asked ({len(cold)} cold opens, {len(ops)} scene openers, "
                        f"{len(psets)} proof cuts): more need cold opens (winner_prep.py), scene openers in "
                        f"{os.path.relpath(OPENERS, HERE)} or labelled library clips of {product}")
    out = out[:n]
    sigs = {}
    for k_, v in enumerate(out):             # first 3 s on screen: the opening picture + line
        sg = (v["opener"]["src"] if v.get("opener") else None, json.dumps(v["cold_open"]), (v["opener"] or {}).get("text") or "")
        if sg in sigs:
            warnings.append(f"{key}: H{k_ + 1} opens like H{sigs[sg] + 1}")
        sigs.setdefault(sg, k_)
    went = [f"H{k_ + 1}" for k_, v in enumerate(out) if v["cold_open"] and before(dict(range=v["cold_open"]))]
    if went:
        warnings.append(f"{key}: {', '.join(went)} open on cold opens an earlier batch already delivered (pipeline/recipes)")
    return dict(versions=out, warnings=warnings)


def spec_for(spec, v):
    """The remix spec of one version: the planned spec with this version's opening (cold open + label, or none), its
    scene opener and its cutaways; the body (start, end, cuts, claim cuts, offer, end card) untouched."""
    s = {k: x for k, x in copy.deepcopy(spec).items() if k not in ("cold_open", "hook_label", "opener", "cutaways")}
    if v.get("cold_open"):
        s["cold_open"] = list(v["cold_open"])
    if v.get("kind") != "opener" and v.get("label"):
        s["hook_label"] = v["label"]
    if v.get("opener"):
        s["opener"] = dict(v["opener"])
    if v.get("cutaways"):
        s["cutaways"] = [dict(c) for c in v["cutaways"]]
    return s


def opener_secs(spec):
    op = spec.get("opener") or {}
    if not op.get("src"):
        return 0.0
    import remix
    return round(min(max(float(op.get("dur") or OPENER_DUR), remix.OPENER_DUR[0]), remix.OPENER_DUR[1]), 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show", help="the versions a winner would get (no render)")
    s.add_argument("winner", help="winner_raws key or ad name (raw198_H5, ACH-SVIT-198-H5, 198-H5)")
    s.add_argument("--versions", type=int, default=DEFAULT_VERSIONS)
    s.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    import winners
    sel = winners.select(a.winner)
    w = sel["winners"][0]
    e = winners.raws()[w["key"]]
    ed = e["edit"]
    spec = dict(raw=e["id"], start=ed.get("start") or 0.0, end=ed.get("end"), cut=ed.get("cut") or [],
                **({"claim_cuts": ed["claim_cuts"]} if ed.get("claim_cuts") else {}), insert_at=ed.get("insert_at"),
                offer_word=ed.get("offer_word"), offer_after=ed.get("offer_after"), burned_captions=bool(ed.get("burned_captions")))
    print(json.dumps(versions(w["key"], spec, a.versions, a.seed, e.get("product")), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
