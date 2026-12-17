#!/usr/bin/env python3
"""AI scene stills and short gap-fill clips for the statics and the ugc videos (owner 2026-10-20, 100 credits per batch).

The real product is always the reference: a still is the real bag (a packshot as the reference image) placed into a new
scene (cafe, street, hallway, flat-lay ...); a clip animates an approved still for 3 s. Real photos and real footage stay the
base of every ad (zips, pockets, hands); this adds scenes the client never filmed, so batches stop looking alike.

Higgsfield is reached through the agent's MCP tools, not from Python, so the flow mirrors the voiceovers:
  1. plan (make_batch.py) calls plan_ai(): picks scenes the product has not shown in its last 3 batches (novelty.py), writes
     $OUT/ai_needed.json: the stills (reference photo, prompt, model, ~1 credit each) and the clips (start still, motion prompt,
     model, 4.5-6 credits each), inside the budget (100 - voiceover - a retry reserve).
  2. the agent generates the stills (generate_image_batch, model gpt_image_2_6, high, 2k), downloads each to its `file`;
  3. `python3 pipeline/ai_gen.py gate --out $OUT`: face check (a worn still is cropped below the chin first), colour and
     sharpness checks, a contact sheet qa/ai_stills.jpg (reference | still) the agent LOOKS AT; `reject AS03 ...` drops any
     that morph the bag or look AI;
  4. the agent generates the clips from the approved stills (generate_video_batch), downloads each to its `file`;
  4b. motion stills (AM.., owner 2026-11-03): a concept static's square still animated 5 s by Kling 3.0 pro with the still as its
     first and last frame; `clips` conforms them square and gates them (moves, closes, starts on the still, no face, no morph);
     brand_statics.render_motion puts the static's own footer over every frame (<static>_motion.mp4);
  5. `python3 pipeline/ai_gen.py clips --out $OUT`: conform to 1080x1920 / 30 fps with the real footage's look (grade, grain,
     sharpness), checks (faces, black / frozen frames, drift), a contact sheet qa/ai_clips.jpg to look at; `reject AC02 ...`;
  6. render applies the result (apply(): a rejected or missing still gives its static back as the real-photo static it
     replaced, a rejected or missing clip is swapped for the block's real spare shot): nothing AI that failed ever ships.
Everything an AI asset cost is in $OUT/ai_needed.json (est_credits); the agent reports the balance before and after.

  python3 pipeline/ai_gen.py show --out $OUT       what to generate (compact), with the estimated credits
  python3 pipeline/ai_gen.py gate --out $OUT       steps 3
  python3 pipeline/ai_gen.py clips --out $OUT      step 5
  python3 pipeline/ai_gen.py reject --out $OUT AS03 AC02 ...
  python3 pipeline/ai_gen.py accept --out $OUT AS04 ...    a still the gate failed on a false alarm you LOOKED at, with the
                                                          requester's OK (dark leather, a wreath read as a face, 50% read as 90%)
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import novelty  # noqa: E402

IMG = dict(model="gpt_image_2_6", params=dict(quality="high", resolution="2k"), cost=2)   # owner 2026-12-08 bake-off: GPT Image 2.6 high beat Nano Banana Pro, Seedream 5.5, FLUX 3.1 (bag kept, words exact, real studio look); 2 credits a still
CLIP_MODELS = {                      # tested 2026-10-20 on the same two stills (cafe push-in, walking on the street); kling4_0: the owner's
    #                                  pick of the 2026-12-08 b-roll bake-off (docs/research/2026-12-broll-bakeoff), every AI b-roll clip since
    "kling4_0": dict(model="kling4_0", params=dict(mode="image-to-video", resolution="1080p", duration=5), cost=18.75, trim=5.0),
    "kling3_0": dict(model="kling3_0", params=dict(mode="std", sound="off", duration=3), cost=4.5, trim=3.0),
    "kling3_0_pro": dict(model="kling3_0", params=dict(mode="pro", sound="off", duration=5), cost=8.75, trim=5.0),   # b-roll since
    #                                  2026-12-17 (owner: the weekly batch is capped at 250 credits; Kling 4.0 was 18.75 a clip)
    "minimax_hailuo": dict(model="minimax_hailuo", params=dict(variant="minimax-2.3", duration=6, resolution="768"),
                           cost=6.0, trim=3.2)}
MOTION = dict(model="kling3_0", params=dict(mode="pro", sound="off", duration=5, aspect_ratio="1:1"), cost=8.75, seconds=5.0)
# (motion stills, owner 2026-11-03; tested that day on a cafe scene: Kling 3.0 pro, the still as its first AND last frame, so the
#  loop has no seam: 8.75 credits; Seedance 2.0 1080p was 60 and Kling 4.0 16.25 for the same 5 s)
MAX_MOTION = 6                       # motion stills a batch makes at most (they cost ~9 credits each)
RESERVE = 8.0                        # credits kept for a re-generation of an AI asset that fails the gate
STATIC_SHARE = 0.4                   # of a batch's statics at most this share are AI scenes (the rest stay real photos)
MAX_STATICS, MAX_CLIPS = 12, 8
HAAR_NEIGHBORS = 9


def cfg():
    try:
        return json.load(open(os.path.join(HERE, "config.json"))).get("budget") or {}
    except (OSError, ValueError):
        return {}


def library():
    return json.load(open(os.path.join(HERE, "data", "ai_scenes.json")))


def noun_of(name):
    n = (name or "").lower()
    if "backpack" in n:
        return "backpack"
    return "bag set" if re.search(r"\bset\b", n) else "handbag"    # (a set's reference shows all its pieces: keep every one)


# ------------------------------------------------------------------ planning
def pick_scenes(lib, noun, n, kinds, recent, rng, theme=None):
    """n scene dicts, kinds cycling through `kinds` (object / worn / hand), each scene once. `recent`: the product's earlier
    scenes, newest first (novelty.recent): a scene never shown comes first, then the one shown longest ago, so every batch
    shows other scenes until the library is used up (22+ scenes, ~16 per batch). A themed scene ("themes": ["christmas"]) is only
    in the pool of a batch of that theme, and there it comes first."""
    th = (theme or "").lower().strip()
    pool = [s for s in lib["scenes"] if noun in (s.get("nouns") or [noun]) and (not s.get("themes") or th in s["themes"])]
    if th and any(th in (s.get("themes") or ()) for s in pool):
        pool = [s for s in pool if th in (s.get("themes") or ())] + [s for s in pool if th not in (s.get("themes") or ())]
    age = {sid: i for i, sid in enumerate(recent)}                    # 0 = the newest batch's
    out, used = [], set()
    for i in range(n):
        want = kinds[i % len(kinds)]
        cand = [s for s in pool if s["id"] not in used and s["kind"] == want] or [s for s in pool if s["id"] not in used]
        if not cand:
            break
        themed = [c for c in cand if th and th in (c.get("themes") or ())]
        cand = themed or ([c for c in pool if c["id"] not in used and th and th in (c.get("themes") or ())] if th else []) or cand
        oldest = max(age.get(s["id"], 10 ** 6) for s in cand)
        s = rng.choice([c for c in cand if age.get(c["id"], 10 ** 6) == oldest])
        used.add(s["id"])
        out.append(s)
    return out


def build_prompt(lib, scene, noun, colour, vertical):
    keep = lib["keep"].format(noun=noun, colour_note=f" ({colour.lower()})" if colour else "")
    face = lib["face"] if scene["kind"] != "object" else ""
    comp = f"Vertical 9:16 composition, the {noun} clearly visible, large in the frame, with space around it." if vertical else \
        f"Portrait 4:5 composition, the {noun} clearly visible and large in the frame."
    return " ".join(x for x in (lib["style"], keep, scene["prompt"].format(noun=noun), face, comp) if x)


AD_PEOPLE = {
    "none": "Nobody is in the picture, not even blurred in the background.",
    "behind": "No face is visible anywhere: nobody looks at the camera, every other person is far away, blurred and facing away.",
    "cropped": "Only hands and forearms are in the frame: no head, no face."}
AD_REAL = ("Every photographic part looks like a real photograph: true-to-life light and colour, real textures and materials, small "
           "natural imperfections, nothing glossy, plastic or computer-generated.")


def ad_kind(fmt):
    """The gate's kind of an AI ad: its format's people rule (none -> object, cropped -> hand, behind -> behind)."""
    return {"none": "object", "cropped": "hand", "behind": "behind"}.get(fmt.get("people") or "none", "object")


STORY_COMPOSE = {                    # (ideas.py layout 'story': where its look puts the words, so the scene leaves that part calm)
    "hook": "Composition: the bag large in the middle of the frame; the top third is calm and simple (a plain wall, sky or soft "
            "background) and both lower corners are calm, for the words.",
    "quote": "Composition: the bag large in the upper half of the frame; the bottom 40% is calm, simple and a little darker (a plain "
             "floor, table top or soft shadow), for the words.",
    "list": "Composition: the whole bag fits inside the middle half of the frame's height with calm space above and below it (the "
             "top fifth and the bottom third are cropped away), nothing important at the very top or bottom.",
    "versus": "Composition: two bags side by side, both inside the middle half of the frame's height with calm space above and below "
              "(the top fifth and the bottom third are cropped away): on the LEFT third a plain, unbranded, slightly worn canvas tote bag "
              "slumped open with things spilling at its top, dull flat light; on the RIGHT, larger and sharper, the real bag of the "
              "reference, closed, in warm light. Nothing written on either bag.",
    "stack": "Composition: the whole bag fits inside the middle half of the frame's height with calm space above and below it (the "
             "top fifth and the bottom third are cropped away), nothing important at the very top or bottom.",
}


def build_ad_prompt(lib, fmt, ad, noun, colour):
    """The prompt of an AI-designed ad (layout 'ad', ideas.py): the format's art direction, the strategist's picture, the keep-the-real-bag
    text, the exact words (each once, nothing else), the people rule and the realism line. The strategist writes only the picture and the
    words; a format of their own brings its art direction."""
    keep = lib["keep"].format(noun=noun, colour_note=f" ({colour.lower()})" if colour else "")
    words = [w.strip() for w in ad.get("words") or [] if w.strip()]
    text = ("The only words in the image, each exactly once and spelled exactly as written: " + " / ".join(f'"{w}"' for w in words) +
            f". Set them as {fmt.get('type') or 'clean, legible type'}, big, sharp and easy to read on a small phone screen (the main line "
            f"spans most of the picture's width), never over the {noun}. No other text anywhere: "
            f"no logos, no brand names, no labels or writing on the {noun}, no watermark.") if words else \
        f"No text, no logos and no writing anywhere in the image."
    import ideas
    offer_w = [w for w in words if re.search(r"\d\s?%|half[- ]price", w, re.I)]
    if offer_w:                       # (Wouter 2026-11-04: the offer is a hero element of every ad, never a footnote)
        text += (f" The offer {' / '.join(chr(34) + w + chr(34) for w in offer_w)} is the boldest, largest wording in the picture, read "
                 f"in under a second" + (", with perfectly drawn numerals and percent sign." if any("%" in w for w in offer_w) else "."))
        story = [w for w in words if w not in offer_w and w.upper() != "LIBRA" and not ideas.offer_only(w)]   # ('OFF', 'Black Friday': the sale)
        if story:                     # (the team 2026-11-04: 'story is not enough': the offer says how much, these lines say why)
            text += (f" {'The line' if len(story) == 1 else 'The lines'} {' / '.join(chr(34) + w + chr(34) for w in story)} "
                     f"{'is' if len(story) == 1 else 'are'} the second voice of the ad: smaller than the offer but clearly readable on a "
                     f"phone, never tiny or faint; the picture shows the moment {'it tells' if len(story) == 1 else 'they tell'}" +
                     (" (a question's answer, never the problem itself)." if any(w.endswith("?") for w in story) else "."))
    people = AD_PEOPLE[fmt.get("people") or "none"]
    if fmt.get("people") == "behind":
        people = (fmt.get("people_note") or "The one person in the picture is seen only from behind, turned away from the camera.") + " " + people
    return " ".join(x for x in (
        fmt.get("art") or "", ((ad.get("scene") or {}).get("prompt") or "").replace("{", "(").replace("}", ")").strip(), keep,
        f"The {noun} is closed and zipped; its inside is never shown.", fmt.get("bag") or "", text, people, AD_REAL,
        f"Portrait 4:5 composition, the {noun} large and clearly visible.") if x)


def read_words(path):
    """The words tesseract reads in a picture (upper case), or None when tesseract is not installed (section 0 installs it)."""
    import tempfile
    from PIL import Image
    exe = shutil.which("tesseract")
    if not exe:
        return None
    got, im = [], Image.open(path).convert("L")
    with tempfile.TemporaryDirectory() as td:
        for sc in (1.0, 0.5, 0.25):      # sparse text at three sizes: small labels read at full size, a poster's huge words when small
            f = os.path.join(td, f"{sc}.png")
            im.resize((max(int(im.width * sc), 1), max(int(im.height * sc), 1)), Image.LANCZOS).save(f)
            try:
                r = subprocess.run([exe, f, "stdout", "--psm", "11"], capture_output=True, text=True, timeout=90)
                got += re.findall(r"[A-Za-z0-9%$£€']+", r.stdout)
            except (OSError, subprocess.TimeoutExpired):
                pass
    return [w.upper().strip("'") for w in got]


def text_check(path, words):
    """{"read", "missing", "extra_pct", "problems"}: the ad's words read back. A % in the picture that the words do not have is a hard
    fail (a wrong offer); words not read back only say 'look' (stylised type fools the OCR: the agent reads the contact sheet)."""
    import difflib
    got = read_words(path)
    if got is None:
        return dict(read=None, problems=["look: no tesseract to read the words: read them on the contact sheet"])
    want = [w.upper().strip("'") for w in re.findall(r"[A-Za-z0-9%$£€']+", " ".join(words))]
    missing = [w for w in dict.fromkeys(want) if len(w) > 2 and w not in got and not difflib.get_close_matches(w, got, 1, 0.75)]
    pct = lambda t: set(re.sub(r"\s", "", x) for x in re.findall(r"\d+\s?%", t.replace(" %", "%")))  # noqa: E731
    have, ok = pct(" ".join(got)), pct(" ".join(want))
    extra = sorted(have - ok)
    # a fragment of the right offer ('0%' of a giant stylised '50%') while the right % was read too, or any one-digit %: OCR, not a wrong
    # offer (only 'look'); a whole other number ('70%' where the words say 50%) stays a hard fail
    frag = [x for x in extra if len(x) <= 2 or ((have & ok) and any(o.endswith(x) for o in ok))]   # ('4%' read off a stamp's ink texture:
    #                                                       a one-digit % is OCR noise, never an offer of ours; a 2-digit one stays a fail)
    hard = [x for x in extra if x not in frag]
    r = dict(read=" ".join(got)[:300], missing=missing, extra_pct=extra, problems=[])
    if hard:
        r["problems"].append(f"a % the words do not have: {', '.join(hard)}")
    if frag:
        r["problems"].append(f"look: {'the right % was read, plus ' if have & ok else ''}a stray % fragment ({', '.join(frag)}): read the offer on the contact sheet")
    if missing:
        r["problems"].append(f"look: words not read back: {' '.join(missing[:8])}")
    return r


def motion_prompt(lib, scene, noun):
    return lib["motion"][scene["kind"]].format(noun=noun)


def motion_still_prompt(what, noun):
    """The prompt of a motion still's clip: the sheet's own `motion` words (what moves) inside the keep-the-bag-still frame."""
    what = what.strip().rstrip(".")
    return (f"Locked-off tripod shot, the camera stays still. Only gentle ambient motion: {what}. The {noun} stays perfectly still, "
            f"exactly the same shape, colour and details, no morphing, it never opens. No people, no hands, no text appears.")


def clip_model_for(scene):
    return "kling3_0_pro"      # (owner 2026-12-17: 250 credits a weekly batch; Kling 4.0, the 2026-12-08 bake-off pick, cost 18.75 a clip)


def plan_ai(*, name, slug, refs, n_statics, n_clips, tts_est, seed, out, grade_refs=(), cap=None, reserve=RESERVE,
            static_layouts=None, log_path=None, boost=0, theme=None, write=True, id_from=1):
    """The AI part of a batch: {"stills": [...], "clips": [...], "est_credits", "budget", "notes"} (also written to
    $OUT/ai_needed.json). refs: [{"file", "colour"}] real packshots (one per colour when the product has them).
    static_layouts: the layouts the AI statics may take (scene / scene_quote / scene_price), in order of use. boost: extra AI
    statics wanted because the real-photo cycle repeats a layout (a product with no reviews / lifestyle photos).
    n_statics / n_clips are the wanted counts; the budget (cap - tts_est - reserve) trims them (clips first)."""
    lib, noun, notes = library(), noun_of(name), []
    rng = random.Random(seed * 7919 + sum(map(ord, slug)))
    cap = float(cap if cap is not None else cfg().get("max_credits_per_batch") or 100)
    budget = max(cap - float(tts_est) - reserve, 0.0)
    refs = [r for r in refs if r.get("file") and os.path.exists(r["file"])]
    if not refs:
        return dict(stills=[], clips=[], est_credits=0.0, budget=dict(cap=cap, tts_est=tts_est, ai_budget=budget),
                    notes=["no packshot to use as the reference image: no AI scenes"])
    want_s = min(MAX_STATICS, int(round(n_statics * STATIC_SHARE)) + max(boost, 0)) if n_statics >= 3 else 0
    n_s = want_s
    n_c = min(MAX_CLIPS, n_clips)

    def cost(ns, nc):                # statics: a 4:5 still each; clips: a 9:16 start still + the clip
        return ns * IMG["cost"] + nc * IMG["cost"] + sum(CLIP_MODELS[clip_model_for(s)]["cost"] for s in kinds_for_clips[:nc])
    avoid_s = novelty.recent(slug, "scene", last=6, log=novelty.load(log_path))        # newest first
    kinds_for_clips = pick_scenes(lib, noun, MAX_CLIPS, ["object", "worn", "object", "hand"], avoid_s, rng, theme)
    while n_c > 0 and cost(n_s, n_c) > budget:
        n_c -= 1
    while n_s > 0 and cost(n_s, n_c) > budget:
        n_s -= 1
    if (n_clips and n_c < n_clips) or n_s < want_s:
        notes.append(f"AI budget {budget:.0f} credits (cap {cap:.0f} - voiceover {tts_est:.0f} - reserve {reserve:.0f}): "
                     f"{n_s} AI statics and {n_c} AI clips instead of the wanted {want_s} / {n_clips}")
    used_refs = novelty.recent(slug, "colour", log=novelty.load(log_path))
    order = sorted(range(len(refs)), key=lambda i: (refs[i].get("colour") in used_refs, i))   # colours not shown lately first

    def ref_for(k):
        return refs[order[k % len(order)]]
    stills, clips = [], []
    s_scenes = pick_scenes(lib, noun, n_s, ["worn", "object", "hand", "object", "worn", "object"], avoid_s, rng, theme)
    layouts = list(static_layouts or ["scene"])
    for k, sc in enumerate(s_scenes):
        r = ref_for(k)
        stills.append(dict(id=f"AS{k + 1:02d}", use="static", scene=sc["id"], kind=sc["kind"], colour=r.get("colour"),
                           layout=layouts[k % len(layouts)], ref=r["file"], aspect="4:5", file=f"ai/AS{k + 1:02d}.png",
                           model=IMG["model"], params=dict(IMG["params"], aspect_ratio="4:5"),
                           prompt=build_prompt(lib, sc, noun, r.get("colour"), False), est_credits=IMG["cost"]))
    avoid_c = [s["scene"] for s in stills] + list(avoid_s)             # (this batch's static scenes count as the newest)
    c_scenes = pick_scenes(lib, noun, n_c, ["object", "worn", "object", "hand"], avoid_c, rng, theme)
    for k, sc in enumerate(c_scenes):
        r = ref_for(k + 3)
        cm = CLIP_MODELS[clip_model_for(sc)]
        sid, cid = f"AV{k + id_from:02d}", f"AC{k + id_from:02d}"
        stills.append(dict(id=sid, use="clip", scene=sc["id"], kind=sc["kind"], colour=r.get("colour"), ref=r["file"],
                           aspect="9:16", file=f"ai/{sid}.png", model=IMG["model"], params=dict(IMG["params"], aspect_ratio="9:16"),
                           prompt=build_prompt(lib, sc, noun, r.get("colour"), True), est_credits=IMG["cost"]))
        clips.append(dict(id=cid, scene=sc["id"], kind=sc["kind"], tags=sc["tags"], start=sid, file=f"ai/clips/{cid}.mp4",
                          model=cm["model"], params=dict(cm["params"], aspect_ratio="9:16"), trim=cm["trim"],
                          prompt=motion_prompt(lib, sc, noun), est_credits=cm["cost"]))
    est = round(sum(x["est_credits"] for x in stills + clips), 2)
    plan = dict(stills=stills, clips=clips, est_credits=est, notes=notes, grade_refs=list(grade_refs),
                budget=dict(cap=cap, tts_est=round(float(tts_est), 2), reserve=reserve, ai_budget=round(budget, 2)))
    if (stills or clips) and write:
        os.makedirs(os.path.join(out, "ai", "clips"), exist_ok=True)
        json.dump(dict(plan, steps=STEPS), open(os.path.join(out, "ai_needed.json"), "w"), indent=1, ensure_ascii=False)
    return plan


STEPS = [
    "1. Upload each distinct `ref` once (media_upload, curl PUT, media_confirm); generate every still with "
    "generate_image_batch (model/params/prompt as listed, medias [{value: media_id, role: image_references}], max 12 per call); "
    "jobs_wait; download each result to $OUT/<file>.",
    "2. python3 pipeline/ai_gen.py gate --out $OUT ; LOOK at $OUT/qa/ai_stills.jpg (reference | still): reject any still where "
    "the bag's shape, colour, handles or hardware differ from the reference, or that looks AI: "
    "python3 pipeline/ai_gen.py reject --out $OUT AS03 ...",
    "3. For every clip whose start still passed: generate_video_batch (start_image = that still's job id, model/params/prompt as "
    "listed); jobs_wait; download to $OUT/<file>. Clips of a rejected still are skipped. If a submission comes back with a preset "
    "recommendation instead of a job, send it again with `declined_preset_id` = that preset's id (the project never uses presets).",
    "3b. Motion stills (AM.. clips, `use: motion`): generate_video_batch with medias [{value: <the still's job id>, role: start_image}, "
    "{value: <the same job id>, role: end_image}] (the same still first and last, so the loop has no seam), model/params/prompt as listed.",
    "4. python3 pipeline/ai_gen.py clips --out $OUT ; LOOK at $OUT/qa/ai_clips.jpg; reject morphing / odd-hand clips with "
    "`reject` (a motion still where the bag changes shape, opens, or anything morphs: `reject AM02`). Then render as usual (it "
    "applies the result; a motion still whose clip failed ships as the still static alone).",
    "Report: credits before -> after (balance), how many AI assets passed. Never ship a still or clip you would not believe is real."]


def load_needed(out):
    p = os.path.join(out, "ai_needed.json")
    return json.load(open(p)) if os.path.exists(p) else None


def gate_path(out):
    return os.path.join(out, "ai", "gate.json")


def load_gate(out):
    try:
        return json.load(open(gate_path(out)))
    except (OSError, ValueError):
        return {}


def save_gate(out, g):
    os.makedirs(os.path.dirname(gate_path(out)), exist_ok=True)
    json.dump(g, open(gate_path(out), "w"), indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ image checks
def _cv():
    import cv2
    import numpy as np
    return cv2, np


def face_boxes(path, haar_too=False):
    """[(x, y, w, h)] faces in an image: YuNet; haar_too adds the Haar frontal/profile hits (a soft signal only: it also fires on
    hair, linen and leather, and misses a chin with no eyes)."""
    cv2, np = _cv()
    import new_product
    img = cv2.imread(path)
    if img is None:
        return []
    dnn, haar = new_product.detectors()
    boxes = []
    s = 900 / max(img.shape[:2])
    small = cv2.resize(img, None, fx=min(s, 1.0), fy=min(s, 1.0), interpolation=cv2.INTER_AREA)
    h, w = small.shape[:2]
    inv = 1.0 / min(s, 1.0)
    if dnn is not None:
        dnn.setInputSize((w, h))
        f = dnn.detect(small)[1]
        for x in (f if f is not None else []):
            if min(x[2], x[3]) >= 0.02 * min(w, h):
                boxes.append((int(x[0] * inv), int(x[1] * inv), int(x[2] * inv), int(x[3] * inv)))
    if haar_too:
        g = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
        m = max(24, int(min(h, w) * 0.06))
        for c in haar or []:   # (minNeighbors 9: the strict 3 of new_product fires on linen, leather and stitching texture)
            for b in c.detectMultiScale(g, scaleFactor=1.1, minNeighbors=HAAR_NEIGHBORS, minSize=(m, m)):
                boxes.append(tuple(int(v * inv) for v in b))
    return boxes


def faces(path, people=True):
    """Faces in an AI picture: the YuNet DNN, the check every static passes again at render (new_product.count_faces). Worn
    scenes are prompted from behind so none shows; what the DNN cannot see (a chin or mouth with no eyes) is caught by the
    agent looking at the contact sheet, and a Haar hit is only a soft flag (gate_still)."""
    import new_product
    return new_product.count_faces(path, strict=False) or 0


def autocrop_face(path, aspect=0.8, keep=0.62):
    """A worn / hand still that shows a face (a chin, a mouth): crop its top edge below the lowest face box (+3% margin), then
    crop the sides back to `aspect` (w/h) around the middle of the picture. True when a clean crop (>= keep of the height,
    no face left) was saved over the file (the original is kept as <name>_orig.png)."""
    from PIL import Image
    boxes = face_boxes(path)
    if not boxes:
        return False
    im = Image.open(path).convert("RGB")
    W, H = im.size
    top = min(H, int(max(b[1] + b[3] for b in boxes) + 0.03 * H))
    if H - top < keep * H:
        return False
    h2 = H - top
    w2 = min(W, int(h2 * aspect))
    x0 = (W - w2) // 2
    crop = im.crop((x0, top, x0 + w2, H))
    orig = os.path.splitext(path)[0] + "_orig.png"
    if not os.path.exists(orig):
        shutil.copy(path, orig)
    crop.save(path)
    return not faces(path)


def bag_ref(path):
    """The reference packshot's bag: its mean colour (Lab) and its crop, found as everything that is not near-white."""
    cv2, np = _cv()
    img = cv2.imread(path)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = (g < 232).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ys, xs = np.where(m > 0)
    if len(xs) < 200:
        return None
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    pix = lab[m > 0]
    pix = pix[:: max(1, len(pix) // 20000)]
    # the bag's body colour = the biggest of 3 colour clusters (a plain mean is pulled grey by the soft shadow and glints)
    _, lbl, cen = cv2.kmeans(pix, 3, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    mean = cen[int(np.bincount(lbl.ravel()).argmax())]
    return dict(lab=mean, crop=img[ys.min():ys.max() + 1, xs.min():xs.max() + 1], area=float(m.mean()))


def colour_share(path, lab, tol=22.0):
    """Share of the picture within `tol` (Lab distance) of the reference bag colour, and the share of its biggest blob."""
    cv2, np = _cv()
    img = cv2.imread(path)
    s = 700 / max(img.shape[:2])
    img = cv2.resize(img, None, fx=min(s, 1.0), fy=min(s, 1.0), interpolation=cv2.INTER_AREA)
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    d = np.sqrt(((L - lab) ** 2).sum(axis=2))
    m = (d < tol).astype(np.uint8)
    n, lbl, stats, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
    big = int(stats[1:, cv2.CC_STAT_AREA].max()) if n > 1 else 0
    return float(m.mean()), big / m.size


def sift_inliers(path, ref_crop):
    """RANSAC inliers of the reference bag's SIFT features in the picture (a soft score: 0-3 = a different bag or a new design)."""
    cv2, np = _cv()
    sift = cv2.SIFT_create(nfeatures=2000)
    kr, dr = sift.detectAndCompute(cv2.cvtColor(ref_crop, cv2.COLOR_BGR2GRAY), None)
    img = cv2.imread(path)
    ks, ds = sift.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
    if dr is None or ds is None or len(kr) < 8 or len(ks) < 8:
        return 0
    good = [m for m, n in (p for p in cv2.BFMatcher().knnMatch(dr, ds, k=2) if len(p) == 2) if m.distance < 0.75 * n.distance]
    if len(good) < 6:
        return len(good)
    src = np.float32([kr[g.queryIdx].pt for g in good]).reshape(-1, 1, 2)
    dst = np.float32([ks[g.trainIdx].pt for g in good]).reshape(-1, 1, 2)
    _, mask = cv2.findHomography(src, dst, cv2.RANSAC, 6.0)
    return int(mask.sum()) if mask is not None else 0


def sharpness(path):
    """Variance of the Laplacian at 900 px (a soft, blurred or smeared picture is low)."""
    cv2, _ = _cv()
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    s = 900 / max(img.shape[:2])
    img = cv2.resize(img, None, fx=min(s, 1.0), fy=min(s, 1.0), interpolation=cv2.INTER_AREA)
    return float(cv2.Laplacian(img, cv2.CV_64F).var())


def gate_still(path, ref_path, kind, crop=True, words=None):
    """{"ok", "problems", "faces", "colour", "inliers", "sharp", "cropped"} of one still. Hard fails: a face (after the crop a
    worn / hand still gets), the bag's colour missing from the picture, a soft picture. A low feature score only says
    "look at it" (the agent's eyes are the real fidelity check)."""
    r = dict(ok=True, problems=[], cropped=False)
    if not os.path.exists(path) or os.path.getsize(path) < 5000:
        return dict(ok=False, problems=["file missing"], cropped=False)
    try:
        n = faces(path, kind != "object")
        if n and kind not in ("object", "behind") and crop and autocrop_face(path):    # (an AI ad is never cropped: it holds its words)
            r["cropped"], n = True, 0
        r["faces"] = n
        if n:
            r["ok"] = False
            r["problems"].append("face")
        elif kind != "object" and face_boxes(path, haar_too=True):
            r["problems"].append("look: a possible face or head (check the top of the picture)")
        ref = bag_ref(ref_path)
        if ref is not None:
            share, blob = colour_share(path, ref["lab"])
            r["colour"] = round(share, 4)
            r["inliers"] = sift_inliers(path, ref["crop"])
            if blob < 0.01:
                r["ok"] = False
                r["problems"].append("the bag's colour is not in the picture")
            elif r["inliers"] < 6:
                r["problems"].append("look: few features of the real bag found (shape / hardware may differ)")
        r["sharp"] = round(sharpness(path), 1)
        if r["sharp"] < 25:
            r["ok"] = False
            r["problems"].append("too soft")
        if words:
            t = text_check(path, words)
            r["text"] = {k: v for k, v in t.items() if k != "problems"}
            r["problems"] += t["problems"]
            if any(not x.startswith("look") for x in t["problems"]):
                r["ok"] = False
    except Exception as e:  # noqa: BLE001 - a broken file is a failed still, never a crash of the batch
        return dict(ok=False, problems=[f"check failed: {type(e).__name__}: {e}"], cropped=False)
    return r


# ------------------------------------------------------------------ contact sheets
def sheet(rows, dest, cols=2, tw=300, th=375):
    """rows: [(label, [image paths])] -> a contact sheet (one row of thumbnails + a label line per entry)."""
    from PIL import Image, ImageDraw
    if not rows:
        return None
    per = max(len(r[1]) for r in rows)
    ncol = min(cols, len(rows))
    cw, ch = per * tw + 8, th + 26
    W = Image.new("RGB", (cw * ncol, ch * ((len(rows) + ncol - 1) // ncol)), "white")
    d = ImageDraw.Draw(W)
    for i, (label, ps) in enumerate(rows):
        x0, y0 = (i % ncol) * cw, (i // ncol) * ch
        d.text((x0 + 4, y0 + 4), label[:60], fill=(0, 0, 0))
        for k, p in enumerate(ps):
            try:
                im = Image.open(p).convert("RGB")
                im.thumbnail((tw, th))
                W.paste(im, (x0 + k * tw + 4, y0 + 22))
            except Exception:  # noqa: BLE001
                d.text((x0 + k * tw + 8, y0 + 40), "unreadable", fill=(200, 0, 0))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    W.save(dest, quality=88)
    return dest


def cmd_gate(out):
    need = load_needed(out)
    if not need:
        sys.exit(f"{out}/ai_needed.json missing: this plan has no AI assets")
    g = load_gate(out)
    g.setdefault("stills", {})
    rows, missing = [], []
    for s in need["stills"]:
        f = os.path.join(out, s["file"])
        if not os.path.exists(f):
            missing.append(s["id"])
            continue
        prev = g["stills"].get(s["id"]) or {}
        r = gate_still(f, s["ref"], s["kind"], crop=s.get("layout") != "ad", words=s.get("words"))
        if prev.get("rejected"):
            r.update(ok=False, rejected=True, problems=r["problems"] + ["rejected by eye"])
        elif prev.get("accepted") and prev.get("mtime") == os.path.getmtime(f) and not r["ok"]:
            r.update(ok=True, accepted=True, mtime=prev["mtime"], problems=r["problems"] + ["passed by eye"])
        g["stills"][s["id"]] = r
        rows.append((f"{s['id']} {s['scene']} ({s['use']}) {'OK' if r['ok'] else 'FAIL ' + '; '.join(r['problems'])}", [s["ref"], f]))
    save_gate(out, g)
    sh = sheet(rows, os.path.join(out, "qa", "ai_stills.jpg"))
    ok = [k for k, v in g["stills"].items() if v["ok"]]
    print(json.dumps(dict(stills_ok=ok, stills_failed={k: v["problems"] for k, v in g["stills"].items() if not v["ok"]},
                          not_generated=missing, sheet=sh, next="LOOK at the sheet (reference | still); `reject` any that differ "
                          "from the real bag; then generate the clips of the passing 9:16 stills (ai_needed.json steps)"), indent=1))


# ------------------------------------------------------------------ clips
def ffprobe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,duration",
                        "-of", "json", path], capture_output=True, text=True)
    try:
        s = json.loads(r.stdout)["streams"][0]
        n, d = (s.get("r_frame_rate") or "30/1").split("/")
        return dict(w=int(s["width"]), h=int(s["height"]), fps=float(n) / float(d or 1), dur=float(s.get("duration") or 0))
    except (ValueError, KeyError, IndexError, ZeroDivisionError):
        return None


def grab(path, times, dest_dir, tag):
    ps = []
    os.makedirs(dest_dir, exist_ok=True)
    for i, t in enumerate(times):
        p = os.path.join(dest_dir, f"{tag}_{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", p], capture_output=True)
        if os.path.exists(p):
            ps.append(p)
    return ps


def look_stats(paths):
    """(mean saturation 0-1, luma contrast = luma std 0-1) over some frames."""
    cv2, np = _cv()
    s, c = [], []
    for p in paths:
        img = cv2.imread(p)
        if img is None:
            continue
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        s.append(hsv[..., 1].mean() / 255.0)
        c.append(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).std() / 255.0)
    return (sum(s) / len(s), sum(c) / len(c)) if s else (None, None)


def grade_match(ai_frames, real_clips, tmp):
    """eq saturation / contrast factors that move the AI clip's look towards the product's real footage (clamped to +-18%)."""
    rs, rc = [], []
    for rcl in real_clips[:4]:
        info = ffprobe(rcl) if os.path.exists(rcl) else None
        if info:
            fr = grab(rcl, [info["dur"] * f for f in (0.2, 0.5, 0.8)], tmp, "real")
            s, c = look_stats(fr)
            if s is not None:
                rs.append(s)
                rc.append(c)
    a_s, a_c = look_stats(ai_frames)
    if not rs or a_s is None or not a_s or not a_c:
        return 1.0, 1.0
    clamp = lambda v: max(0.82, min(1.18, v))  # noqa: E731
    return round(clamp(sum(rs) / len(rs) / a_s), 3), round(clamp(sum(rc) / len(rc) / a_c), 3)


def conform(src, dst, trim, sat=1.0, con=1.0):
    """The AI clip as the ugc renderer wants a source: 1080x1920, 30 fps, no sound, `trim` s, a phone-footage look (the
    sharpness a real clip has after its 1080p encode, a little grain so the surface is not plastic-smooth)."""
    vf = (f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
          f"eq=saturation={sat}:contrast={con},unsharp=5:5:0.45:5:5:0.0,noise=alls=4:allf=t,format=yuv420p")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", f"{trim:.2f}", "-an", "-vf", vf, "-c:v", "libx264",
                        "-preset", "medium", "-crf", "17", "-movflags", "+faststart", dst], capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(dst)


def gate_clip(path, tmp, kind="object"):
    r = dict(ok=True, problems=[])
    info = ffprobe(path)
    if not info or info["dur"] < 1.5:
        return dict(ok=False, problems=["unreadable or too short"])
    fr = grab(path, [0.1, info["dur"] * 0.5, max(info["dur"] - 0.2, 0.2)], tmp, "gate")
    cv2, np = _cv()
    ims = [cv2.imread(p) for p in fr]
    if len(ims) < 3 or any(i is None for i in ims):
        return dict(ok=False, problems=["frames unreadable"])
    luma = [float(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY).mean()) for i in ims]
    if min(luma) < 12:
        r["ok"] = False
        r["problems"].append("black frame")
    d = float(np.abs(cv2.resize(ims[0], (270, 480)).astype(np.float32) - cv2.resize(ims[-1], (270, 480)).astype(np.float32)).mean())
    r["motion"] = round(d, 1)
    if d < 1.2:
        r["ok"] = False
        r["problems"].append("frozen (no motion)")
    if d > 70:
        r["ok"] = False
        r["problems"].append("wild change between first and last frame")
    n = max(faces(p) for p in fr)
    if n:
        r["ok"] = False
        r["problems"].append("face")
    r["faces"] = n
    return r


def conform_motion(src, dst, seconds):
    """A motion still's clip as render_motion wants it: square 1080, 30 fps, no sound, `seconds` long (no grade or grain: the
    still it starts and ends on is the static's own photo)."""
    vf = "scale=1080:1080:force_original_aspect_ratio=increase,crop=1080:1080,fps=30,format=yuv420p"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", f"{seconds:.2f}", "-an", "-vf", vf, "-c:v", "libx264",
                        "-preset", "medium", "-crf", "17", "-movflags", "+faststart", dst], capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(dst)


def gate_motion(path, tmp, still=None):
    """A motion still's clip: readable and 3 s+, no black frame, no face, it moves (a little), nothing changes wildly (a morph), the
    loop closes (its last frame is its first) and it starts on the still."""
    info = ffprobe(path)
    if not info or info["dur"] < 3:
        return dict(ok=False, problems=["unreadable or under 3 s"])
    d_ = info["dur"]
    fr = grab(path, [0.05, d_ * 0.25, d_ * 0.5, d_ * 0.75, max(d_ - 0.08, 0.1)], tmp, "motion")
    cv2, np = _cv()
    ims = [cv2.imread(p) for p in fr]
    if len(ims) < 5 or any(i is None for i in ims):
        return dict(ok=False, problems=["frames unreadable"])
    g = [cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (360, 360)).astype(np.float32) for i in ims]
    r = dict(ok=True, problems=[])
    if min(float(x.mean()) for x in g) < 12:
        r["problems"].append("black frame")
    move = max(float(np.abs(g[0] - x).mean()) for x in g[1:4])
    seam = float(np.abs(g[0] - g[-1]).mean())
    r.update(motion=round(move, 1), seam=round(seam, 1))
    if move < 0.6:
        r["problems"].append("frozen (no motion)")
    if move > 40:
        r["problems"].append("wild change inside the clip (a morph?)")
    if seam > 3:                      # (Kling with the still as its last frame: ~1.5; a clip that ignored it: as much as it moved)
        r["problems"].append("the loop does not close (its last frame is not its first)")
    if still and os.path.exists(still):
        s0 = cv2.imread(still)
        if s0 is not None:
            s0 = cv2.resize(cv2.cvtColor(s0, cv2.COLOR_BGR2GRAY), (360, 360)).astype(np.float32)
            r["start_vs_still"] = round(float(np.abs(s0 - g[0]).mean()), 1)
            if r["start_vs_still"] > 25:
                r["problems"].append("it does not start on its still")
    n = max(faces(p) for p in fr)
    if n:
        r["problems"].append("face")
    r["faces"] = n
    r["ok"] = not r["problems"]
    return r


def cmd_clips(out):
    need = load_needed(out)
    if not need:
        sys.exit(f"{out}/ai_needed.json missing: this plan has no AI assets")
    g = load_gate(out)
    g.setdefault("clips", {})
    tmp = os.path.join(out, "_tmp", "ai")
    real = [p for p in need.get("grade_refs") or [] if os.path.exists(p)]
    rows, missing, skipped = [], [], []
    for c in need["clips"]:
        st = (g.get("stills") or {}).get(c["start"]) or {}
        raw = os.path.join(out, c["file"])
        done = raw[:-4] + "_c.mp4"
        if not st.get("ok"):
            skipped.append(c["id"])
            g["clips"][c["id"]] = dict(ok=False, problems=["its start still did not pass"])
            continue
        if not os.path.exists(raw):
            missing.append(c["id"])
            continue
        was = g["clips"].get(c["id"]) or {}
        if c.get("use") == "motion":     # a motion still: square, its own still first and last, no grade (it is the static's photo)
            if not conform_motion(raw, done, c.get("seconds") or MOTION["seconds"]):
                g["clips"][c["id"]] = dict(ok=False, problems=["conform failed"])
                continue
            r = gate_motion(done, tmp, os.path.join(out, "ai", f"{c['start']}.png"))
            if was.get("rejected"):
                r.update(ok=False, rejected=True, problems=r["problems"] + ["rejected by eye"])
            g["clips"][c["id"]] = r
            info = ffprobe(done) or {"dur": 5}
            rows.append((f"{c['id']} motion {c['scene']} {'OK' if r['ok'] else 'FAIL ' + '; '.join(r['problems'])}",
                         grab(done, [0.2, info["dur"] * 0.35, info["dur"] * 0.65, info["dur"] - 0.2], os.path.join(out, "qa", "_ai"),
                              c["id"])))
            continue
        sf = grab(raw, [0.1, 1.0, 2.0], tmp, c["id"] + "_ai")
        sat, con = grade_match(sf, real, tmp)
        if not conform(raw, done, c["trim"], sat, con):
            g["clips"][c["id"]] = dict(ok=False, problems=["conform failed"])
            continue
        r = gate_clip(done, tmp, c["kind"])
        r.update(grade=dict(saturation=sat, contrast=con))
        if was.get("accepted") and was.get("mtime") == os.path.getmtime(raw) and not r["ok"]:
            r.update(ok=True, accepted=True, mtime=was["mtime"], problems=r["problems"] + ["passed by eye"])
        if was.get("rejected"):
            r.update(ok=False, rejected=True, problems=r["problems"] + ["rejected by eye"])
        g["clips"][c["id"]] = r
        info = ffprobe(done) or {"dur": 3}
        rows.append((f"{c['id']} {c['scene']} {'OK' if r['ok'] else 'FAIL ' + '; '.join(r['problems'])}",
                     grab(done, [0.2, info["dur"] * 0.4, info["dur"] * 0.7, info["dur"] - 0.2], os.path.join(out, "qa", "_ai"), c["id"])))
    save_gate(out, g)
    sh = sheet(rows, os.path.join(out, "qa", "ai_clips.jpg"), cols=1, tw=150, th=266)
    print(json.dumps(dict(clips_ok=[k for k, v in g["clips"].items() if v["ok"]],
                          clips_failed={k: v["problems"] for k, v in g["clips"].items() if not v["ok"]},
                          not_generated=missing, skipped=skipped, sheet=sh,
                          next="LOOK at the sheet (4 frames per clip): `reject` a clip where the bag morphs, a hand looks wrong or "
                               "it looks AI; then render"), indent=1))


def cmd_reject(out, ids):
    g = load_gate(out)
    for i in ids:
        sec = "clips" if i.startswith(("AC", "AM")) else "stills"
        e = g.setdefault(sec, {}).setdefault(i, {})
        e.update(ok=False, rejected=True)
        e["problems"] = list(dict.fromkeys((e.get("problems") or []) + ["rejected by eye"]))
        if sec == "stills":       # its clip cannot stand on a rejected start still
            need = load_needed(out) or {}
            for c in need.get("clips") or []:
                if c["start"] == i:
                    g.setdefault("clips", {}).setdefault(c["id"], {}).update(ok=False, problems=["its start still was rejected"])
    save_gate(out, g)
    print(f"rejected: {', '.join(ids)}")


def cmd_accept(out, ids):
    """Pass stills the automatic gate failed on a false alarm that the agent LOOKED at on the contact sheet and the person who
    asked for the batch approved (2026-11-23: the colour check misses dark leather, the face check fires on a wreath or an empty
    chair, OCR reads 50% as 90%). Only for a still that shows the real bag, the right words and no face; a new file at that id (a
    remake) is gated afresh. Clips too (2026-11-24, owner-approved: the face check fires on hair seen from behind and on scenes
    with nobody in them), after their 4 frames on qa/ai_clips.jpg were looked at."""
    g = load_gate(out)
    nd = load_needed(out) or {}
    need = {s["id"]: s for s in (nd.get("stills") or []) + (nd.get("clips") or [])}
    for i in ids:
        if i not in need or not os.path.exists(os.path.join(out, need[i]["file"])):
            sys.exit(f"{i}: no generated still or clip with this id in ai_needed.json")
        sec = "clips" if i.startswith(("AC", "AM")) else "stills"
        if sec == "clips" and not os.path.exists(os.path.join(out, need[i]["file"])[:-4] + "_c.mp4"):
            sys.exit(f"{i}: run `clips` first (a clip is passed by eye after its 4 frames were looked at)")
        e = g.setdefault(sec, {}).setdefault(i, {})
        e.update(ok=True, accepted=True, rejected=False, mtime=os.path.getmtime(os.path.join(out, need[i]["file"])))
        e["problems"] = list(dict.fromkeys((e.get("problems") or []) + ["passed by eye"]))
    save_gate(out, g)
    print(f"accepted: {', '.join(ids)}")


def available(out, kind, i):
    """True when the AI asset passed its gate and its file exists (clips: the conformed copy)."""
    e = (load_gate(out).get(kind) or {}).get(i) or {}
    return bool(e.get("ok"))


def clip_file(out, cid):
    """The conformed clip file of an AI clip (ai/clips/AC01_c.mp4)."""
    return os.path.join("ai", "clips", f"{cid}_c.mp4")


def static_file(out, sid):
    return os.path.join("ai", f"{sid}.png")


CLIP_RE = re.compile(r"(?:^|/)ai/clips/(AC\d+)_c\.mp4$")
PRISTINE = "_ai_before"


def _pristine(out, rel):
    """The plan's own copy of a file (the first apply saves it): every apply starts from it, so a later gate that passes
    more assets brings them back, and a static or shot swapped for a failed asset can be swapped again."""
    src, dst = os.path.join(out, rel), os.path.join(out, PRISTINE, rel)
    if not os.path.exists(dst) and os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(src, dst)
    return dst if os.path.exists(dst) else src


def apply(out):
    """Makes the plan match what passed the gate. A scene static whose still failed (or was never made) goes back to the
    real-photo static it replaced (statics.json, and its name in plan.json); an AI clip that failed or is missing is swapped,
    in every spec (the project bodies and their hook versions), for the block's next real spare shot, or dropped.
    Idempotent. Returns {statics_ai, statics_back, clips_ai, clips_swapped, clips_dropped, changed}."""
    need = load_needed(out)
    if not need:
        return None
    g = load_gate(out)
    ok_s = {i for i, v in (g.get("stills") or {}).items() if v.get("ok") and os.path.exists(os.path.join(out, "ai", f"{i}.png"))}
    ok_c = {i for i, v in (g.get("clips") or {}).items() if v.get("ok") and os.path.exists(os.path.join(out, clip_file(out, i)))}
    rep = dict(statics_ai=[], statics_back=[], clips_ai=sorted(ok_c), clips_swapped=0, clips_dropped=0, motion_ai=[], motion_dropped=[],
               changed=False)
    # ---- statics
    sp = os.path.join(out, "statics.json")
    if os.path.exists(sp):
        st = json.load(open(_pristine(out, "statics.json")))
        rename = {}
        for k, ad in enumerate(st.get("ads") or []):
            ai, fb = ad.get("ai"), ad.pop("fallback", None)
            if not ai:
                continue
            if ai["id"] in ok_s:
                rep["statics_ai"].append(ad["name"])
                if (g.get("stills") or {}).get(ai["id"], {}).get("accepted"):
                    ai["eye_ok"] = True       # passed by eye (cmd_accept): the static render's face check takes the person's look
                if fb:
                    rename[fb["name"]] = ad["name"]
                mo = ad.get("motion")
                if mo and mo.get("id") in ok_c:
                    rep["motion_ai"].append(ad["name"])
                elif mo:                  # its clip failed or was never made: the still static ships alone
                    ad.pop("motion")
                    rep["motion_dropped"].append(ad["name"])
            elif fb:
                st["ads"][k] = fb
                rep["statics_back"].append(f"{ad['name']} -> {fb['name']}")
                rename[ad["name"]] = fb["name"]
        if json.dumps(st, sort_keys=True) != json.dumps(json.load(open(sp)), sort_keys=True):
            json.dump(st, open(sp, "w"), indent=1)
            rep["changed"] = True
        pp = os.path.join(out, "plan.json")
        plan = json.load(open(pp))
        names = [rename.get(n, n) for n in plan.get("statics") or []]
        if names != plan.get("statics"):
            plan["statics"] = names
            json.dump(plan, open(pp, "w"), indent=1, ensure_ascii=False)
            rep["changed"] = True
    # ---- video specs
    cid = lambda x: (CLIP_RE.search(str(x[0])) or [None, None])[1]  # noqa: E731
    bad = lambda x: bool(cid(x)) and cid(x) not in ok_c  # noqa: E731
    files = [f for f in glob.glob(os.path.join(out, "*.json")) + glob.glob(os.path.join(out, "_before_hooks", "*.json"))
             if os.path.basename(f) not in ("plan.json", "statics.json", "ai_needed.json", "compliance.json", "ad_copy.json",
                                            "tts_needed.json", "tts_said.json")]
    hp = os.path.join(out, PRISTINE, "applied.json")     # md5 of every spec this apply wrote: a spec that differs from it was
    try:                                                    # hand-edited since (a QA fix, CLAUDE.md 5.4): it becomes the new
        wrote = json.load(open(hp))                         # pristine copy, so the next render keeps the fix
    except (OSError, ValueError):
        wrote = {}
    md5 = lambda f: hashlib.md5(open(f, "rb").read()).hexdigest()  # noqa: E731
    for f in files:
        rel = os.path.relpath(f, out)
        pz = os.path.join(out, PRISTINE, rel)
        if rel in wrote and os.path.exists(pz) and md5(f) != wrote[rel]:
            shutil.copy(f, pz)
            rep.setdefault("hand_edited", []).append(rel)
        try:
            spec = json.load(open(_pristine(out, rel)))
        except (OSError, ValueError):
            continue
        if not isinstance(spec, dict) or spec.get("mode") != "ugc" or "ai/clips/" not in json.dumps(spec):
            continue
        spare_all = [x for x in spec.get("spare_broll") or [] if not bad(x)]
        for blk in spec.get("blocks") or []:
            if "broll" not in blk:
                continue
            spares = [x for x in blk.get("spare") or [] if not bad(x)]
            used = {(str(x[0]), x[1]) for x in blk["broll"] if not bad(x)}
            new = []
            for x in blk["broll"]:
                if not bad(x):
                    new.append(x)
                    continue
                alt = next((y for y in spares + spare_all if not cid(y) and (str(y[0]), y[1]) not in used), None)
                if alt:
                    used.add((str(alt[0]), alt[1]))
                    new.append(list(alt[:2]) + [x[2] if len(x) > 2 else 1.0] + list(alt[3:]))
                    rep["clips_swapped"] += 1
                else:
                    rep["clips_dropped"] += 1
            blk["broll"], blk["spare"] = new, spares
            if not spares:
                blk.pop("spare", None)
        spec["spare_broll"] = spare_all
        if json.dumps(spec, sort_keys=True) != json.dumps(json.load(open(f)), sort_keys=True):
            json.dump(spec, open(f, "w"), indent=1)
            rep["changed"] = True
        wrote[rel] = md5(f)
    if wrote:
        os.makedirs(os.path.dirname(hp), exist_ok=True)
        json.dump(wrote, open(hp, "w"), indent=1)
    return rep


def summary(out):
    """One dict for the plan / run report: counts, credits, the assets that shipped."""
    need, g = load_needed(out) or {}, load_gate(out)
    return dict(stills=len([s for s in need.get("stills", []) if s["use"] == "static"]), clips=len(need.get("clips", [])),
                est_credits=need.get("est_credits", 0), stills_ok=sorted(k for k, v in (g.get("stills") or {}).items() if v.get("ok")),
                clips_ok=sorted(k for k, v in (g.get("clips") or {}).items() if v.get("ok")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["show", "gate", "clips", "reject", "accept"])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if a.cmd == "gate":
        return cmd_gate(out)
    if a.cmd == "clips":
        return cmd_clips(out)
    if a.cmd == "reject":
        return cmd_reject(out, a.ids)
    if a.cmd == "accept":
        return cmd_accept(out, a.ids)
    need = load_needed(out)
    if not need:
        sys.exit("no ai_needed.json in " + out)
    print(json.dumps(dict(budget=need["budget"], est_credits=need["est_credits"], notes=need.get("notes"),
                          stills=[f"{s['id']} {s['use']} {s['scene']} {s['aspect']} ref={os.path.basename(s['ref'])} ({s.get('colour') or '-'})" for s in need["stills"]],
                          clips=[f"{c['id']} {c['scene']} {c['model']} from {c['start']}" for c in need["clips"]]), indent=1))


if __name__ == "__main__":
    sys.exit(main())
