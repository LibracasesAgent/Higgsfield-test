#!/usr/bin/env python3
"""Match what a script SAYS to what a footage moment SHOWS (Julian 2026-10-21: "the b-roll must match what is said": a line about the
snap close showed the strap).

footage_index.py label-sheets / label-merge give every usable library clip `moments` [{t, tags, q, desc}]: tags from a fixed vocabulary
(footage_index.TAGS) for the frame at time t. This module turns a spoken phrase into the tags it asks the picture for (`wants`) and scores
a moment's tags against them (`score`). make_batch.ugc_board picks each phrase's shot with it.

  python3 pipeline/shotmatch.py "Keys go in one gold side zip, phone in the other."     # -> the wants of a phrase
"""
import os
import re
import sys

# what a phrase asks for: tag -> (words that ask for it, weight). Specific features weigh most (a line about the clasp needs the clasp).
WANT = {
    "snap": (r"snaps?|clasps?|clicks?(?!\s+(?:buy|the link|here|below))|magnet\w*|buckles?|fasten\w*|one[- ]hand|closures?|clos(?:e|es|ing)", 5),
    "side_zip": (r"side zips?|gold (?:side )?zips?|zips? on (?:each|both|either) side|each side", 5),
    "zip": (r"zips?|zippers?|zipped|unzip\w*", 3),
    "zip_hand": (r"opens?|pull\w*|slides?|unzip\w*|open and close", 2),
    "lock": (r"locks?|lockable|locked|padlock\w*|secur\w*|anti[- ]theft|theft|thie[fv]\w*|pickpocket\w*|rfid|cut[- ]resistant", 4),
    "pocket": (r"pockets?|hidden|passports?|cards?|flat against", 4),
    "inside": (r"inside|compartments?|organi[sz]\w*|divided|lining|interior|room for|spacious|space", 4),
    "packing": (r"phones?|wallets?|keys?|lipstick|bottles?|tablets?|laptops?|books?|sunglasses|chargers?|essentials|everything|fits?|"
                r"pack\w*|stuff|items?|things", 3),
    "strap": (r"straps?|adjust\w*|crossbody|cross-body|ways to wear|(?:three|3) ways|hands[- ]free|shoulder", 4),
    "tie": (r"ties?|tied|loop\w*|wraps?|chair|table leg|hook", 4),
    "worn": (r"wear\w*|worn|carry\w*|crossbody|shoulder|walk\w*|out the door|hands[- ]free", 2),
    "walking": (r"walk\w*|commut\w*|on the move|streets?|markets?|stations?", 2),
    "placed": (r"tables?|desks?|chairs?|sits?|stands?|upright|hang\w*|hooks?|floor|seat", 2),
    "hero": (r"looks?|styles?|stylish|silhouette|elegant|expensive|beautiful|gorgeous|shape", 1),
    "leather": (r"leather|soft|scratch\w*|water[- ]resistant|stitch\w*|hardware|texture|grain|material|finish", 3),
    "pouch": (r"pouch\w*|matching", 4),
    "colours": (r"colou?rs?|shades?|red|brown|black|blue|gr[ae]y|burgundy|beige|ginger|chocolate", 3),
    "cafe": (r"caf[eé]|coffee|latte|your table", 4),
    "coffee": (r"coffees?|lattes?|cups?|tumblers?|takeaway|to-go", 4),           # (Julian 2026-11-04: 'one hand holds the coffee' shows the cup)
    "closing": (r"shut\w*|clos(?:e|es|ing)|press(?:es|ed)?|clicks? (?:shut|closed)|fasten\w*", 4),       # the act of closing it (a hand
    #                                                       at the clasp / zip), not a frame where the clasp is merely visible ('snap')
    "search": (r"find\w*|search\w*|dig\w*|rummag\w*|look\w* for|reach\w* (?:in|into)|grab\w*|takes? out|pull\w* out|fish\w* (?:out|for)", 4),
    "street": (r"streets?|walk\w*|market|city|town", 2),
    "stairs": (r"stairs?", 3),
    "home": (r"home|morning|bedroom|kitchen|living room", 2),
    "office": (r"desk|office|work|lunch", 2),
    "car": (r"car|driv\w*|travel\w*|trip|airport|flight|train|journey", 3),
    "shop": (r"shop\w*|store|checkout", 3),
    "crowd": (r"crowd\w*|rush hour|packed (?:train|platform|station|street|market|high street)", 4),
    "door": (r"door|leaving|out the door|hurry", 2),
    "handheld": (r"by the handle|by its handle|in your hand", 2),
    "outdoor": (r"outside|outdoors?|park|garden|sunshine|weekend", 2),
    # scenes and things a line names that the picture must show (owner 2026-11-24, after B054-B056: "if she says tote, a tote should
    # be shown, but our bag is showing"; before this a line about a place was free and got any packing shot). Only AI scene clips and
    # clips labelled with these tags answer them; a photo / unlabelled clip under them is 'unverified'.
    "station": (r"stations?|platforms?|trains?|ticket gates?|the gate", 4),
    "market": (r"(?:christmas )?markets?|stalls?", 4),
    "till": (r"till|checkout|card reader|counter|queue\w*", 4),
    "party": (r"part(?:y|ies)|dinner (?:out|party)|restaurant", 4),      # ('work, errands, dinner' is a list of plans, not a scene)
    "tree": (r"(?:christmas )?tree", 4),
    "gift": (r"gifts? box|gift[- ]wrap\w*|presents?|wrap(?:ped|ping)? (?:it|them)|the lid|box open|unwrap\w*", 4),
    "tote": (r"totes?", 5),
    "night": (r"tonight|the night|bedroom|suitcase|before a (?:christmas )?trip", 4),
}
# what a chapter's feature tag asks for ('ONE-HAND CLASP' -> the clasp), always on top of the words of the phrase
FEATURE = [
    (r"clasp|snap|closure|click", ("snap",)),
    (r"side zip", ("side_zip", "zip")),
    (r"lockable|lock|anti-?theft|security zip|cut-resistant", ("lock", "zip")),
    (r"table security|table strap|tie", ("tie", "placed", "strap")),
    (r"rfid", ("pocket", "inside")),
    (r"pocket", ("pocket",)),
    (r"compartment|room for|organi|storage|fits", ("inside", "packing")),
    (r"ways to wear|strap|crossbody|adjust", ("strap", "worn")),
    (r"leather|soft|finish|look|timeless", ("leather", "hero")),
    (r"set|pouch", ("pouch",)),
    (r"colou?r", ("colours",)),
    (r"zip", ("zip", "zip_hand")),
]
# what a labelled moment's free description (footage_index label-merge `desc`) adds to its tags: the things the fixed vocabulary has no
# tag for or that labellers left out ('hand with coffee', 'hand reaches into open bag', 'hands press brass snap closed': closing), read
# narrowly (a 'close-up' is not the clasp closing; 'hands close in on' is not closing)
DESC = {
    "coffee": r"coffees?|lattes?|cups?|tumblers?|takeaway",
    "search": r"reach\w* (?:in|into)|dig\w*|rummag\w*|search\w*|pulls? (?:\w+ )?out|takes? (?:\w+ )?out|grab\w*|fish\w*|looks? (?:in|for)|finds?",
    "closing": r"press\w* (?:\w+ ){0,3}(?:snap|clasp|tab|button|flap|shut|closed)|snaps? (?:it |the \w+ )?(?:shut|closed)|"
               r"clos(?:es|ing) (?:the |its |her )?(?:\w+ )?(?:flap|snap|clasp|bag|zip)|hands? close (?!in\b)(?:the |its |her )?\w+|"
               r"(?:flap|snap|clasp|zip|pocket) (?:is )?(?:pressed|clicked|closed|shut)|zips? (?:it |the \w+ )?(?:up|shut|closed)|fasten\w*",
    "inside": r"inside|interior|lining|open bag|bag (?:held )?open|top view",
    "worn": r"worn|crossbody|cross-body|on (?:her |the )?shoulder|on (?:her |the )?hip",
    "strap": r"crossbody|cross-body|strap",
    "walking": r"walk\w*|steps?|stairs",
}
_DESC = {t: re.compile(r"(?<![a-z])(?:%s)(?![a-z])" % rx, re.I) for t, rx in DESC.items()}
CHAPTER_SHARE = 0.6          # a chapter's own wants weigh this much of a phrase's (the phrase says more than the chapter)
MISS = -4.0                  # a phrase that names a specific feature (weight >= 4) and a moment that shows none of its wants
UNMET = -2.0                 # each specific thing the phrase names that the moment does not show, when it shows something else asked
#                              ('shut the bag again' and a frame where the clasp is only visible: the chapter's clasp cue is no excuse)
WEAK = -2.5                  # a soft / partly hidden frame
SPECIFIC = 4

_RE = {t: re.compile(r"(?<![a-z])(?:%s)(?![a-z])" % rx, re.I) for t, (rx, _) in WANT.items()}
FOLD = {"snap": {"snap", "clasp", "close"}, "zip": {"zip"}, "zip_hand": {"zip", "hand"}, "side_zip": {"zip", "side"}, "lock": {"lock", "secure"},
        "pocket": {"pocket"}, "inside": {"inside"}, "packing": {"pack", "item", "hand"}, "strap": {"strap"}, "tie": {"strap", "hang"},
        "worn": {"wear", "shoulder"}, "walking": {"walk"}, "handheld": {"hand"}, "placed": {"table", "hang"}, "hero": {"hero"},
        "leather": {"leather", "detail"}, "pouch": {"pouch"}, "colours": {"colour"}, "cafe": {"cafe", "coffee"}, "street": {"walk"},
        "stairs": {"stairs"}, "coffee": {"coffee", "cafe"}, "search": {"inside", "hand"}, "closing": {"close", "hand"}, "home": {"room"}, "office": {"table"}, "car": {"car"}, "shop": {"shop"}, "crowd": {"walk"}, "door": {"door"}}


def wants(text, feature=None, show=()):
    """{tag: weight} the picture of this phrase should show: the tags its words ask for, the chapter's feature tag and its `show` tags
    (a strategist's own cue: ['snap', 'hand']) at CHAPTER_SHARE of their weight. A phrase with 'open' or 'close' only counts them with a
    zip / snap word nearby (a bag 'opens' everywhere)."""
    text = re.sub(r"\bblack friday\b|\bcyber monday\b", " ", text or "", flags=re.I)   # ('Black Friday' is no colour)
    text = re.sub(r"\bno (?:\w+ )?(?:clips?|buckles?|clasps?|snaps?|magnets?)\b", " ", text, flags=re.I)   # ('no plastic clips, no
    #                                                     bulky buckles' names what the bag does NOT have: no clasp shot, B065 P02)
    w = {t: WANT[t][1] for t, rx in _RE.items() if rx.search(text)}
    if not ({"zip", "side_zip", "snap", "pocket"} & set(w)):
        w.pop("zip_hand", None)
    if "closing" in w and (re.search(r"close (?:up|to|by)|up close", text or "", re.I) or not re.search(
            r"(?<![a-z])(?:shut\w*|clos(?:e|es|ing)|press(?:es|ed)?|clicks? (?:shut|closed)|fasten\w*)(?![a-z-])", text or "", re.I)):
        w.pop("closing")          # ('up close' is near, not closing)
    if "snap" in w and not re.search(r"snap|clasp|click|magnet|buckle|fasten", text or "", re.I):
        w.pop("snap")             # ('close' alone is not the clasp; 'one hand holds a coffee' is the cup: Julian 2026-11-04)
    if "closing" in w and not ({"snap", "zip", "side_zip"} & set(w)):   # ('shut the bag again', 'close it': a hand closing it, on the
        w["snap"] = w["zip"] = 2.0                                      # clasp or the zip: the bag's own footage decides)
    if "search" in w:                                   # (a hand finding things is a hand in the open bag)
        w["inside"] = max(w.get("inside", 0.0), WANT["inside"][1] * CHAPTER_SHARE)
    for t in list(show) + [x for rx, ts in FEATURE if feature and re.search(rx, feature, re.I) for x in ts]:
        if t in WANT:
            w[t] = max(w.get(t, 0.0), WANT[t][1] * CHAPTER_SHARE)
    return w


def score(tags, want, q="good"):
    """How well a moment (its tag set, quality) answers wants: the weights of the wanted tags it shows; a specific want (a feature)
    that nothing of the moment answers costs MISS; a weak frame costs WEAK."""
    if not want:
        return 0.0 if q == "good" else WEAK
    tags = set(tags or ())
    hit = sum(w for t, w in want.items() if t in tags)
    s = hit + (MISS if hit == 0 and max(want.values()) >= SPECIFIC else UNMET * misses(tags, want) if hit else 0.0)
    return s + (WEAK if q == "weak" else 0.0)


def misses(tags, want):
    """How many specific things (weight >= SPECIFIC) the phrase names that the moment does not show."""
    tags = set(tags or ())
    return sum(1 for t, w in (want or {}).items() if w >= SPECIFIC and t not in tags)


def desc_tags(desc):
    """The tags a labelled moment's description adds (DESC): 'hand with coffee' -> coffee, 'hand reaches into open black bag' ->
    search + inside, 'hands press brass snap closed' -> snap."""
    return {t for t, rx in _DESC.items() if rx.search(desc or "")}


def tags_of_text(text):
    """The vocabulary tags a free text (a hand-written clip note, a file name: 'back pocket 4k', 'side zip keys') speaks of."""
    return {t for t, rx in _RE.items() if rx.search(text or "")}


def fold(tags):
    """The old footage keywords (make_batch.kw_terms) of a tag set, so the keyword matcher still sees a labelled moment."""
    return set().union(*(FOLD.get(t, set()) for t in tags)) if tags else set()


# ---- the footage / caption blocker (owner 2026-11-05: "the footage sometimes doesn't match the captions ... it should not happen") ----
# A shot passes when the picture at the seconds it plays shows something the words said over it ask for. Only a line that names a
# specific feature (a want of weight >= SPECIFIC: the clasp, a zip, the pocket, the inside, the strap, the lock, the pouch, a tie)
# is judged; a line about a mood or a place is free. Data: clip_index.json `moments` (tags per labelled frame).
NEAR = 2.0                   # a labelled frame this close to the shot's seconds counts as what it shows
FAR = 5.0                    # no frame that close: the nearest frame within FAR s; none: the shot is unverified
_IDX = {}
OFFER_RX = re.compile(r"\d+\s?%|\bpercent\b|\bhalf[- ]price\b|\btap the link\b|\bblack friday\b|\bcyber monday\b|\bfree (?:matching )?pouch", re.I)


def moment_index(path=None):
    """{clip id: [(t, tags, q)]} of every labelled clip (clip_index.json), cached."""
    import json
    import os
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "clip_index.json")
    if path not in _IDX:
        try:
            rows = json.load(open(path))
        except (OSError, ValueError):
            rows = []
        _IDX[path] = {str(r.get("id")): [(float(m.get("t", 0)), set(m.get("tags") or ()), m.get("q", "good")) for m in r.get("moments") or []]
                      for r in rows if r.get("id") and r.get("moments")}
        for k, v in bank_moments(os.path.join(os.path.dirname(path), "clip_bank.json")).items():
            _IDX[path].setdefault(k, v)
    return _IDX[path]


def bank_moments(path):
    """{clip id: [(t, tags, q)]} of the hand-picked clip_bank.json clips, which clip_index.json does not label: the tags their own
    note and key speak of, at each vetted moment ('good') or spread over the clip. Before this a bank clip under a feature line was
    always 'unverified' (Julian's call 2026-11-20: 'some clips are not matching the subtitles'; B052's unverified shots were all bank
    clips). A clip marked "never" (a face in frame) carries no labels: it stays unverified and is never picked anyway."""
    import json
    try:
        bank = json.load(open(path))
    except (OSError, ValueError):
        return {}
    out = {}
    for sec, d in bank.items():
        if sec == "winner_raws" or not isinstance(d, dict):
            continue
        for key, e in d.items():
            if not isinstance(e, dict) or not e.get("id") or e.get("never"):
                continue
            tags = tags_of_text(f"{e.get('notes') or ''} {key.replace('_', ' ')}")
            if not tags:
                continue
            dur = float(e.get("dur") or 0)
            ts = [float(t) for t in e.get("good") or []] or [dur * k / 4 for k in range(4)] if dur else [0.0]
            out[str(e["id"])] = [(t, set(tags), "good") for t in ts]
    return out


def src_key(src):
    """The clip id of a segment's src: a Drive id, or a cached file named after it (pipeline/cache/media/<id>.mp4)."""
    import os
    b = os.path.basename(str(src or ""))
    return b.rsplit(".", 1)[0] if "." in b else b


SCENES = {"station", "market", "till", "party", "tree", "gift", "tote", "night", "crowd", "cafe"}   # place / thing wants: the real
#                              library rarely has them; an AI scene clip of that scene answers them (ai_tags), the blocker judges them
AI_TAGS = {}                 # {src: tags} of the batch's AI scene clips (ai_tags(out)): what the scene's own description shows


def ai_tags(out):
    """{'ai/clips/ACnn_c.mp4': tags} of a batch's AI scene clips, read from ai_needed.json: the clip's tags and its scene's own words
    (scene_text: the strategist's / rework scene, never the keep-the-real-bag text, which names straps and zips of every bag)."""
    import json
    import os
    try:
        need = json.load(open(os.path.join(out, "ai_needed.json")))
    except (OSError, ValueError):
        return {}
    st = {s["id"]: s for s in need.get("stills") or []}
    res = {}
    for c in need.get("clips") or []:
        s = st.get(c.get("start")) or {}
        txt = " ".join([str(c.get("scene") or "").replace("_", " "), " ".join(c.get("tags") or ()), s.get("scene_text") or "",
                        c.get("scene_text") or ""])
        res[f"ai/clips/{c['id']}_c.mp4"] = tags_of_text(txt) | set(c.get("tags") or ()) & set(WANT)
    return res


def shows(src, start, dur, speed=1.0, idx=None):
    """The tags the picture of a shot shows (the clip from `start` for dur*speed s), or None when the source has no labels (a photo,
    a new product's clip, a presenter take): then the shot is unverified. An AI scene clip shows its scene (AI_TAGS)."""
    if str(src) in AI_TAGS:
        return set(AI_TAGS[str(src)])
    ms = (idx if idx is not None else moment_index()).get(src_key(src))
    if not ms:
        return None
    a, b = float(start), float(start) + float(dur) * float(speed or 1.0)
    near = [m for m in ms if a - NEAR <= m[0] <= b + NEAR and m[2] != "bad"]
    if not near:
        d, m = min(((min(abs(m[0] - a), abs(m[0] - b)), m) for m in ms if m[2] != "bad"), default=(None, None), key=lambda x: x[0] if x[0] is not None else 1e9)
        if m is None or d > FAR:
            return None
        near = [m]
    return set().union(*(m[1] for m in near))


# what else shows a want well enough (a line about the compartments over a hand at the inner zip pocket is the right picture)
ALSO = {"inside": {"pocket", "packing", "zip_hand"}, "pocket": {"inside", "pouch"}, "packing": {"inside", "pocket"}, "lock": {"zip", "side_zip", "zip_hand"},
        "strap": {"worn"}, "side_zip": {"zip"}, "zip": {"side_zip", "zip_hand"}, "zip_hand": {"zip", "side_zip"}, "tie": {"placed", "gift"},
        "pouch": set(), "snap": set(), "leather": {"hero"}}


def answers(tags, want):
    """True when a picture showing `tags` answers wants (one of them, or what ALSO says shows it)."""
    tags = set(tags or ())
    return any(t in tags or ALSO.get(t, set()) & tags for t in want)


def specific_wants(text, feature=None, show=()):
    """The wants of a text that the picture MUST answer (weight >= SPECIFIC), {} for a line about a mood or a place."""
    w = wants(text, feature, show)
    return {t: x for t, x in w.items() if x >= SPECIFIC}


def verify(tags, text, feature=None, show=()):
    """(verdict, specific wants) of a shot whose picture shows `tags` (None: unlabelled) under these words: 'ok' (no specific want, or
    the picture shows one of the line's wants), 'mismatch' (it shows none of them), 'unverified' (specific wants, no labels)."""
    sp = specific_wants(text, feature, show)
    if not sp:
        return "ok", sp
    if tags is None:
        return "unverified", sp
    return ("ok" if answers(tags, wants(text, feature, show)) else "mismatch"), sp


def said_in(words, a, b, edge=0.08):
    """The words of a transcript ([{w, s, e}], ad seconds) heard in the window a-b (a word overlapping it by more than `edge`)."""
    return " ".join(str(w.get("w", "")) for w in words or () if float(w["s"]) < b - edge and float(w["e"]) > a + edge)


def audit(lf, idx=None, skip=()):
    """The blocker's check of a rendered video (storyboard's _<name>_longform.json: `segments` in order, `transcript` in ad seconds):
    [{at, dur, src, start, words, wants, shows, verdict}] for every shot under a specific line. skip: sources never judged (the
    presenter's takes, the end card)."""
    out, t = [], 0.0
    words = lf.get("transcript") or []
    for s in lf.get("segments") or []:
        L = float(s.get("dur") or 0)
        a, b = t, t + L
        t = b
        src = str(s.get("src") or "")
        if not L or src in skip or src.startswith("talk/") or "/talk/" in src:
            continue
        said = said_in(words, a, b)
        if not said or OFFER_RX.search(said):      # (the offer: the end card and the packshot are the picture)
            continue
        tg = shows(src, s.get("start", 0), L, s.get("speed", 1.0), idx)
        v, sp = verify(tg, said)
        if sp:
            out.append(dict(at=round(a, 2), dur=round(L, 2), src=src, start=s.get("start"), words=said, wants=sorted(sp),
                            shows=sorted(tg) if tg is not None else None, verdict=v))
    return out


def audit_lines(rows):
    """('shot mismatch: ...' lines, 'shot unverified: ...' lines) of audit() rows, for the render log and the QA report."""
    bad = [f"shot mismatch: {r['at']:.1f}s '{r['words'][:60]}' wants {'/'.join(r['wants'])}, the picture shows "
           f"{'/'.join(r['shows']) or 'nothing labelled'} ({src_key(r['src'])[:12]} @{r['start']})" for r in rows if r["verdict"] == "mismatch"]
    unv = [f"shot unverified: {r['at']:.1f}s '{r['words'][:50]}' wants {'/'.join(r['wants'])} ({src_key(r['src'])[:24]}: no labels)"
           for r in rows if r["verdict"] == "unverified"]
    return bad, unv


def coverage(lf, idx=None, skip=()):
    """How much of a rendered video's narration has a picture that shows what is said (owner 2026-12-08: "whatever the narrator is
    saying is not matching the video ... very minimum part"). Every spoken shot is one of: 'match' (its labels answer the line's specific
    wants), 'mismatch', 'planned' (the spec's segment carries `shows_line`: an AI b-roll clip made for exactly that line, or a library
    shot the edit director picked for it by eye), 'unchecked' (a story line no label can judge and nobody planned a picture for: the
    random b-roll the owner sees). Returns {spoken, match, planned, mismatch, unchecked (seconds), share (match+planned / spoken),
    rows}."""
    t, words = 0.0, lf.get("transcript") or []
    acc = dict(spoken=0.0, match=0.0, planned=0.0, mismatch=0.0, unchecked=0.0)
    rows = []
    for s in lf.get("segments") or []:
        L = float(s.get("dur") or 0)
        a, b = t, t + L
        t = b
        src = str(s.get("src") or "")
        if not L or src in skip or src.startswith("talk/") or "/talk/" in src:
            continue
        said = said_in(words, a, b)
        if not said or OFFER_RX.search(said):
            continue
        acc["spoken"] += L
        tg = shows(src, s.get("start", 0), L, s.get("speed", 1.0), idx)
        v, sp = verify(tg, said)
        kind = "planned" if s.get("shows_line") else ("match" if sp and v == "ok" else "mismatch" if v == "mismatch" else
                                                     "unchecked")
        acc[kind] += L
        rows.append(dict(at=round(a, 2), dur=round(L, 2), words=said, kind=kind, src=src_key(src)[:24]))
    acc = {k: round(v, 1) for k, v in acc.items()}
    acc["share"] = round((acc["match"] + acc["planned"]) / acc["spoken"], 3) if acc["spoken"] else 1.0
    acc["rows"] = rows
    return acc


if __name__ == "__main__":
    if sys.argv[1:2] == ["--coverage"]:       # python3 pipeline/shotmatch.py --coverage $OUT/_<name>_longform.json ...
        import json as _j
        for f in sys.argv[2:]:
            c = coverage(_j.load(open(f)))
            print(f"{os.path.basename(f)[:60]}: {c['share']:.0%} of {c['spoken']:.0f}s narration shows what is said "
                  f"(match {c['match']}s, planned {c['planned']}s, mismatch {c['mismatch']}s, unchecked {c['unchecked']}s)")
        sys.exit(0)
    import json as _json
    if sys.argv[1:2] == ["--audit"]:          # python3 pipeline/shotmatch.py --audit $OUT/_<name>_longform.json
        for f in sys.argv[2:]:
            b_, u_ = audit_lines(audit(_json.load(open(f))))
            print(f, f"{len(b_)} mismatch, {len(u_)} unverified")
            for x in b_ + u_:
                print("  ", x)
        sys.exit(0)
    for t in sys.argv[1:]:
        print(t, "->", wants(t))
