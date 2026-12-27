#!/usr/bin/env python3
"""Tests of the winner multiplier: remix.py's opener / cutaways spec fields and multiplier.py's versions.

  python3 pipeline/tests/test_multiplier.py      # no network, no Drive: synthetic local RAW + clips (ffmpeg), committed data
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import remix  # noqa: E402

SAID = ("Hello there. This bag has a hidden pocket in the back. Inside are divided compartments for your keys. "
        "Every one is made by hand. It took a long time to get right. It is fifty percent off today. Get yours now.")


def make_media(d):
    """raw.mp4 (20 s, a voice-like tone, its transcript raw_words.json), clip.mp4 (6 s with sound), mute.mp4 (6 s, no sound)."""
    def ff(*args):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)
    ff("-f", "lavfi", "-i", "testsrc=s=108x192:r=24:d=20", "-f", "lavfi", "-i", "sine=f=220:d=20", "-shortest",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", os.path.join(d, "raw.mp4"))
    ff("-f", "lavfi", "-i", "testsrc2=s=108x192:r=24:d=6", "-f", "lavfi", "-i", "sine=f=440:d=6", "-shortest",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", os.path.join(d, "clip.mp4"))
    ff("-f", "lavfi", "-i", "testsrc2=s=108x192:r=24:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", os.path.join(d, "mute.mp4"))
    words, t = [], 0.3
    for k, w in enumerate(SAID.split()):           # ~0.3 s a word, 0.5 s pauses after a sentence
        words.append(dict(w=w, s=round(t, 2), e=round(t + 0.28, 2)))
        t += 0.3 + (0.5 if w.endswith(".") else 0.0)
    json.dump(words, open(os.path.join(d, "raw_words.json"), "w"))
    os.utime(os.path.join(d, "raw_words.json"))
    return words


def base_spec():
    return dict(raw="raw.mp4", cold_open=None, offer_word="fifty", offer_title="50% OFF", offer_sub="+ FREE WALLET",
                end_title="The Luxury Hobo Bag", burned_captions=False)


def at(words, w):
    return next(x for x in words if x["w"].strip(".,").lower() == w)


def test_plain_spec_unchanged_by_empty_fields(d, words):
    s = base_spec()
    a = remix.build(s, d, {})
    b = remix.build(dict(s, opener=None, cutaways=[]), d, {})
    c = remix.build(dict(s, opener={}, cutaways=None), d, {})
    assert json.dumps(a, default=str) == json.dumps(b, default=str) == json.dumps(c, default=str)
    segs, audio, ov, total, breaks = a
    assert segs[0] == dict(src="raw.mp4", start=0.0, dur=round(remix.dur(os.path.join(d, "raw.mp4")), 3))
    assert all(len(p) <= 4 for p in audio)                           # no gain on any RAW slice
    assert not any(o["type"] == "hook" for o in ov)


def test_opener(d, words):
    s = dict(base_spec(), cold_open=[at(words, "this")["s"] - 0.1, at(words, "back")["e"] + 0.2], hook_label="SAFE")
    plain = remix.build(s, d, {})
    info = {}
    segs, audio, ov, total, breaks = remix.build(dict(s, opener=dict(src="clip.mp4", start=1.0, dur=5.0, text="Not again.")), d, info)
    od = remix.OPENER_DUR[1]                                         # 5 s asked: clamped to 3 s
    assert info["opener"] == od and segs[0]["src"] == "clip.mp4" and segs[0]["opener"] and segs[0]["dur"] == od
    assert audio[0][:4] == ("slice", "clip.mp4", 1.0, 1.0 + od) and audio[0][4] == remix.OPENER_GAIN   # its own sound, low
    assert abs(total - plain[3] - od) < 0.01                         # the body is untouched: only the opener is added
    hook = next(o for o in ov if o["type"] == "hook")
    assert hook["text"] == "Not again." and hook["at"] == 0.0 and hook["dur"] == od   # a label follows: no hold over it
    lab = next(o for o in ov if o["type"] == "label")
    assert abs(lab["at"] - (od + 0.1)) < 0.01                        # the cold open's label after the opener
    assert info["words"][0]["s"] >= od                               # nobody speaks during the opener
    assert round(od, 2) in breaks
    # a silent clip: silence under the opener; no label: the hook text holds into the creator's first words
    segs, audio, ov, total, _ = remix.build(dict(base_spec(), opener=dict(src="mute.mp4", start=0.5, dur=2.0, text="Hold on.")), d, {})
    assert audio[0] == ("silence", 2.0)
    assert next(o for o in ov if o["type"] == "hook")["dur"] == round(2.0 + remix.OPENER_HOLD, 2)
    segs, audio, ov, total, _ = remix.build(dict(base_spec(), opener=dict(src="clip.mp4", start=0.5, dur=2.0, text="x", mute=True)), d, {})
    assert audio[0] == ("silence", 2.0)                              # mute (an AI clip's own sound): silence


def test_cutaways(d, words):
    s = base_spec()
    plain = remix.build(s, d, {})
    pk, ks = at(words, "hidden"), at(words, "compartments")
    cw = [dict(at=pk["s"], dur=2.0, src="clip.mp4", start=0.5),
          dict(at=ks["s"], dur=9.0, src="mute.mp4", start=0.0),              # 9 s asked: clamped to 3 s
          dict(at=at(words, "fifty")["s"] - 0.2, dur=1.5, src="clip.mp4", start=2.0),   # over the offer card: dropped
          dict(at=pk["s"] + 0.5, dur=1.5, src="clip.mp4", start=3.0)]       # overlaps the first: dropped
    info = {}
    segs, audio, ov, total, _ = remix.build(dict(s, cutaways=cw), d, info)
    assert abs(total - plain[3]) < 0.01                                      # same length
    assert audio == plain[1]                                                 # the RAW sound plays on, unchanged
    cuts = [x for x in segs if x.get("cutaway")]
    assert [x["src"] for x in cuts] == ["clip.mp4", "mute.mp4"] and cuts[1]["dur"] == remix.CUT_DUR[1]
    assert abs(sum(x["dur"] for x in segs) - sum(x["dur"] for x in plain[0])) < 0.01
    assert len(info["cutaways"]) == 2 and abs(info["cutaways"][0][0] - pk["s"]) < 0.01
    assert json.dumps(ov) == json.dumps(plain[2])                            # same captions anchors, offer and end card
    ok = remix.cutaway_list(dict(s, cutaways=cw), words, remix.dur(os.path.join(d, "raw.mp4")), quiet=True)
    assert len(ok) == 2
    # never with burned-in captions; never across a cut
    assert remix.cutaway_list(dict(s, cutaways=cw, burned_captions=True), words, 20.0, quiet=True) == []
    cut = [[pk["s"] + 0.8, pk["s"] + 1.0]]
    assert remix.cutaway_list(dict(s, cutaways=cw[:1], cut=cut), words, 20.0, quiet=True) == []


def test_mix_with_opener_gain(d, words):
    """The opener's own sound is levelled on its own, OPENER_GAIN under the voice, and joined after the voice's loudnorm (inside
    it, the dynamic filter lifted a quiet opener to the voice's level); the length is the pieces' sum."""
    out = os.path.join(d, "mix.wav")
    remix.mix_audio([("slice", "clip.mp4", 0.0, 2.0, remix.OPENER_GAIN), ("slice", "raw.mp4", 0.0, 12.0), ("silence", 0.5)], d, out)
    assert abs(remix.dur(out) - 14.5) < 0.05
    op, voice = remix.lufs(out, 0.3, 1.7), remix.lufs(out, 2.5, 13.5)
    assert abs(voice + 16) < 1.5 and voice - op > 10, (op, voice)


def test_multiplier_versions():
    """The multiplier on a committed winner: N versions, every opening different, the body the same, cutaways on the creator's
    feature lines showing what they name (shotmatch), only usable face-free clips of the winner's product."""
    import multiplier
    import projects
    import shotmatch
    key = "raw198_H5"
    e = json.load(open(multiplier.BANK))["winner_raws"][key]
    ed = e["edit"]
    spec = dict(raw=e["id"], start=0.0, end=None, cut=ed.get("cut") or [], insert_at=ed.get("insert_at"), offer_word=ed.get("offer_word"),
                offer_after=None, burned_captions=False, cold_open=ed["cold_opens"][0]["range"], hook_label=ed["cold_opens"][0]["label"])
    mv = multiplier.versions(key, spec, n=8, seed=1, product="Hobo Bag", h1=spec["cold_open"], sent={},
                             opener_sent=dict(clips=set(), recent=set(), lines=set(), scenes={}))
    vs = mv["versions"]
    kinds = [v["kind"] for v in vs]
    assert vs[0]["kind"] == "cold" and vs[0]["cold_open"] == spec["cold_open"]      # H1 = the planned opening
    assert kinds.count("proof") == multiplier.N_PROOF and 1 <= kinds.count("cold") <= multiplier.MAX_COLD
    if multiplier.load_openers():
        assert kinds.count("opener") >= 1 and len(vs) == 8
    sigs = {((v.get("opener") or {}).get("src"), json.dumps(v["cold_open"])) for v in vs}
    assert len(sigs) == len(vs)                                                      # every first 3 s differ
    specs = [multiplier.spec_for(spec, v) for v in vs]
    bodies = {json.dumps(projects.body_of(s), sort_keys=True) for s in specs}
    assert len(bodies) == 1                                                          # one body
    lib = {r["id"]: r for r in multiplier.library("Hobo Bag")}
    ws = multiplier.transcript(key)
    used = []
    for v, s in zip(vs, specs):
        if v["kind"] == "opener":
            assert s["opener"]["src"] in lib and "hook_label" not in s and multiplier.line_ok(s["opener"]["text"], "Hobo Bag")
            used.append(s["opener"]["src"])
        for c in s.get("cutaways") or []:
            r = lib[c["src"]]
            assert r["faces"] == "none" and r["usable"] == "yes" and r["product"] == "Hobo Bag"
            said = " ".join(w["w"] for w in ws if c["at"] - 0.05 <= w["s"] < c["at"] + c["dur"])
            tg = shotmatch.shows(c["src"], c["start"], c["dur"])
            assert shotmatch.verify(tg, said)[0] in ("ok",), (said, tg)
            used.append(c["src"])
        if s.get("cutaways"):
            assert len(remix.cutaway_list(s, ws, e["dur"], quiet=True)) == len(s["cutaways"])
            heard = " ".join(w["w"] for c in s["cutaways"] for w in ws if c["at"] <= w["s"] < c["at"] + c["dur"])
            if v["kind"] == "proof":
                assert "workshop" not in heard                                           # 'closing my workshop' is no zip
            assert "closing my workshop" not in heard.lower()
    assert len(used) == len(set(used))                                               # a clip once per project
    names = [v["angle"] for v in vs]
    assert all(n.isalnum() and n == n.lower() for n in names)


def test_ai_opener_fallback():
    """An opener the library can't show (fewer than AI_BELOW real clips for its tags) takes a usable AI clip we already have
    (ai_assets.json), muted; one the library shows never does (real footage first, CLAUDE.md rule 1)."""
    import multiplier
    fresh = dict(clips=set(), lines=set(), scenes={})
    real = multiplier.load_openers
    try:
        multiplier.load_openers = lambda: [dict(id="crowd_bump", scene="crowd", tags=["street", "crowd"], products=["any"],
                                                lines=["Did that guy just walk into you?"])]
        ops, _ = multiplier.pick_openers("Hobo Bag", 1, seed=1, sent=fresh)
        assert len(ops) == 1 and ops[0]["src"].startswith("https://") and ops[0].get("ai") and not ops[0]["audio"]
        multiplier.load_openers = lambda: [dict(id="street_walk", scene="street", tags=["street", "walking"], products=["any"],
                                                lines=["Did that guy just walk into you?"])]
        ops, _ = multiplier.pick_openers("Hobo Bag", 2, seed=1, sent=fresh)
        assert ops and not any(o.get("ai") or o["src"].startswith("http") for o in ops)
    finally:
        multiplier.load_openers = real
    v = dict(kind="opener", label="x", cold_open=None, opener=dict(src="https://x/y.mp4", start=0.3, dur=2.4, text="x", ai="id", mute=True))
    assert multiplier.spec_for({"raw": "r"}, v)["opener"]["mute"] is True


def test_colour_choice():
    """Every winner RAW names its bag colour; the multiplier never shows a clearly different colour (owner 2026-12-23: no black
    bag in a brown-bag story): a moment's colour comes from its own description, then the clip's colour field / folder."""
    import multiplier as M
    assert M.families("woman in red top, brown bag on shoulder") == {"brown"}          # (the top is no bag)
    assert M.families("hand opens zipped inner pocket inside black bag") == {"black"}
    assert M.families("navy bag on car seat") == {"blue"} and M.families("black/brown", anchored=False) == {"black", "brown"}
    assert M.colour_fit({"brown"}, {"brown"}) == 2 and M.colour_fit({"black"}, {"brown"}) == 0
    assert M.colour_fit({"black", "brown"}, {"brown"}) == 0 and M.colour_fit({"black", "brown"}, {"brown", "black"}) == 2
    assert M.colour_fit(set(), {"brown"}) == 1 and M.colour_fit({"black"}, set()) == 1
    bank = json.load(open(M.BANK))["winner_raws"]
    for k, e in bank.items():
        f = M.families(e.get("colour") or "", anchored=False)
        assert f and (f == {"mixed"} or f <= set(M.FAMILY.values())), (k, e.get("colour"))
    assert M.winner_colour(bank["raw290_H5"]) == {"brown"} and M.winner_colour(bank["raw339_H5"]) == set()
    e = bank["raw290_H5"]
    spec = dict(raw=e["id"], start=0.0, end=None, cut=[], insert_at=e["edit"]["insert_at"], offer_word="50", burned_captions=False)
    mv = M.versions("raw290_H5", spec, n=8, seed=1, product="Hobo Bag", sent={}, opener_sent=dict(clips=set(), recent=set(), lines=set(), scenes={}))
    lib = {r["id"]: r for r in M.library("Hobo Bag")}
    shown = []
    for v in mv["versions"]:
        for c in ([v["opener"]] if v.get("opener") else []) + (v.get("cutaways") or []):
            r = lib[c["src"]]
            t = c["start"] + c["dur"] * 0.35
            m = min(r["moments"], key=lambda m: abs(float(m["t"]) - t))
            shown.append(M.colour_fit(M.moment_colour(r, m), {"brown"}))
    assert shown and 0 not in shown and shown.count(2) >= len(shown) - 1, shown
    ops, _ = M.pick_openers("Hobo Bag", 4, colour={"black"}, sent=dict(clips=set(), recent=set(), lines=set(), scenes={}))
    assert ops and all(o["colour"] in ("black", "colour unknown") for o in ops), [o["colour"] for o in ops]


def test_opener_freshness():
    """A daily run takes another opener clip than the ones a batch of the last 7 days used (committed recipes), while another
    eligible clip exists; a clip used a month ago is fresh again; with nothing else left the recent one is used and flagged."""
    import datetime
    import multiplier as M
    with tempfile.TemporaryDirectory() as d:
        today = datetime.date(2026, 12, 23)
        for day, src in ((today - datetime.timedelta(days=3), "CLIP_RECENT"), (today - datetime.timedelta(days=30), "CLIP_OLD")):
            f = os.path.join(d, day.isoformat(), "mult")
            os.makedirs(f)
            json.dump(dict(raw="x", opener=dict(src=src, text="Hello there you.", scene="busy_street")), open(os.path.join(f, "a.json"), "w"))
        sent = M.sent_openers(roots=[d], today=today)
        assert sent["recent"] == {"CLIP_RECENT"} and sent["clips"] == {"CLIP_RECENT", "CLIP_OLD"}
    fresh = dict(clips=set(), recent=set(), lines=set(), scenes={})
    first, _ = M.pick_openers("Hobo Bag", 1, seed=1, sent=fresh, colour={"brown"})
    again, _ = M.pick_openers("Hobo Bag", 1, seed=1, sent=dict(fresh, recent={first[0]["src"]}, clips={first[0]["src"]}), colour={"brown"})
    assert again[0]["id"] == first[0]["id"] and again[0]["src"] != first[0]["src"] and not again[0]["recent"]
    lib = M.library("Hobo Bag")
    op = next(o for o in M.load_openers() if o["id"] == first[0]["id"])
    others = {c[1]["id"] for c in M.opener_clips(lib, op, {"brown"})} - {first[0]["src"]}
    real = M.load_openers
    try:
        M.load_openers = lambda: [op]
        last, _ = M.pick_openers("Hobo Bag", 1, seed=1, avoid_clips=others, colour={"brown"},
                                 sent=dict(fresh, recent={first[0]["src"]}, clips={first[0]["src"]}))
    finally:
        M.load_openers = real
    assert last and last[0]["src"] == first[0]["src"] and last[0]["recent"]            # nothing else fits: used, flagged


def test_two_winners_one_plan():
    """One plan with two winners (the daily batch with winners: 2): no opener clip twice in the plan, every version named by
    what it tests, 0 credits; the remix length range reaches 150 s (the #1 winner, 290-H5, runs 134 s)."""
    import make_batch
    assert make_batch.qa_range(dict(engine="remix", format="remix")) == (15, 150)
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "make_batch.py"), "plan", "--pipeline", "winners", "--winners",
                            "raw290_H5,raw198_H5", "--versions", "8", "--no-ledger", "--request", "test", "--out", d],
                           capture_output=True, text=True, timeout=900)
        assert r.returncode == 0, r.stderr[-2000:]
        p = json.load(open(os.path.join(d, "plan.json")))
        assert len(p["projects"]) == 2 and p["est_credits"] == 0
        ops = [json.load(open(os.path.join(d, h["name"] + ".json"))).get("opener") for x in p["projects"] for h in x["hooks"]]
        srcs, lines = [o["src"] for o in ops if o], [o["text"].lower() for o in ops if o]
        assert len(srcs) >= 4 and len(srcs) == len(set(srcs)), srcs
        assert len(lines) == len(set(lines)), lines                                 # (no opener line twice either)


def _versions(key, n=8, **kw):
    import multiplier as M
    e = json.load(open(M.BANK))["winner_raws"][key]
    ed = e["edit"]
    spec = dict(raw=e["id"], start=ed.get("start") or 0.0, end=ed.get("end"), cut=ed.get("cut") or [], insert_at=ed.get("insert_at"),
                offer_word=ed.get("offer_word"), offer_after=ed.get("offer_after"), burned_captions=bool(ed.get("burned_captions")),
                **({"claim_cuts": ed["claim_cuts"]} if ed.get("claim_cuts") else {}))
    fresh = dict(clips=set(), recent=set(), recent_cut=set(), lines=set(), scenes={})
    return e, spec, M.versions(key, spec, n, 1, e.get("product"), sent={}, opener_sent=fresh, **kw)


def test_deep_remix_versions():
    """Owner 2026-12-27 (Meta's Andromeda groups near-identical ads): the default 8 = 3 cold opens, 2 scene openers, 1 proof cut,
    2 deep remixes. A deep remix shows real library footage over 36-50 % of the body (1.5-3 s shots, inside the body, clear of the
    offer and end cards), every shot passing the render's footage check, of the winner's colour, no clip twice in the project and
    none with a face noted, the box captions, and opens on the strongest cold open nobody else uses (the offer one first)."""
    import multiplier as M
    import remix
    import shotmatch
    e, spec, mv = _versions("raw290_H5")
    vs = mv["versions"]
    assert [v["kind"] for v in vs] == ["cold"] * 3 + ["opener"] * 2 + ["proof"] + ["deep"] * 2, [v["kind"] for v in vs]
    deep = [v for v in vs if v["kind"] == "deep"]
    assert deep[0]["type"] == "offer" and deep[0]["angle"] == "deepremix"                   # (its offer cold open, no dated line)
    opens = [json.dumps(v["cold_open"]) for v in vs if v["kind"] != "opener"]
    assert len(opens) == len(set(opens))                                                    # every version opens differently
    ws, lib = M.transcript("raw290_H5"), {r["id"]: r for r in M.library("Hobo Bag")}
    clips = [c["src"] for v in vs for c in ([v["opener"]] if v.get("opener") else []) + (v.get("cutaways") or [])]
    assert len(clips) == len(set(clips))                                                    # no clip twice in the project
    for v in deep:
        s_ = M.spec_for(spec, v)
        assert s_["caption_style"] == "box" and s_["cold_open"] == v["cold_open"]
        assert M.DEEP_COVER[0] <= v["cover"] <= M.DEEP_COVER[1]
        assert len(remix.cutaway_list(s_, ws, e["dur"], quiet=True)) == len(v["cutaways"])  # all valid: in the body, off the cards
        for c in v["cutaways"]:
            assert M.DEEP_MIN - 0.01 <= c["dur"] <= M.DEEP_MAX + 0.01
            r = lib[c["src"]]
            assert not M.face_noted(r) and r["faces"] == "none"
            said = " ".join(w["w"] for w in ws if w["s"] < c["at"] + c["dur"] - 0.08 and w["e"] > c["at"] + 0.08)
            assert shotmatch.verify(shotmatch.shows(c["src"], c["start"], c["dur"]), said)[0] == "ok", said
            m = min(r["moments"], key=lambda m: abs(float(m["t"]) - (c["start"] + c["dur"] * 0.35)))
            assert M.colour_fit(M.moment_colour(r, m), {"brown"}) > 0


def test_deep_fallbacks():
    """Short of spoken openings: fewer cold opens (raw198: 4 cold opens + its top = 5 openings for 2 cold, 2 deep, 1 proof);
    burned-in captions: no proof, no deep, scene openers fill the 8 (raw339); 4 versions: no deep remix."""
    _, _, mv = _versions("raw198_H5")
    ks = [v["kind"] for v in mv["versions"]]
    assert len(ks) == 8 and ks.count("deep") == 2 and ks.count("proof") == 1 and ks.count("cold") == 2, ks
    _, _, mv = _versions("raw339_H5")
    ks = [v["kind"] for v in mv["versions"]]
    assert len(ks) == 8 and "deep" not in ks and "proof" not in ks and ks.count("opener") == 6, ks
    _, _, mv = _versions("raw290_H5", n=4)
    assert "deep" not in [v["kind"] for v in mv["versions"]]


def test_deep_spec_checks(d, words):
    """A deep remix's spec: its caption look passes to longform (remix.caption_opts), the body comparison ignores it (the voice
    body is H1's), projects.deep_cover measures its footage share; projects.deep_share counts the body frames whose picture
    differs from H1's (the caption bands left out)."""
    import multiplier as M
    import projects
    e, spec, mv = _versions("raw290_H5")
    v = next(x for x in mv["versions"] if x["kind"] == "deep")
    s_ = M.spec_for(spec, v)
    assert remix.caption_opts(s_)["caption_style"] == "box"
    h1 = M.spec_for(spec, mv["versions"][0])
    assert json.dumps(projects.body_of(s_), sort_keys=True) == json.dumps(projects.body_of(h1), sort_keys=True)
    assert projects.deep_cover(s_, "raw290_H5") >= projects.DEEP_MIN_SHARE
    assert projects.deep_cover(h1, "raw290_H5") == 0.0
    a, b, c = (os.path.join(d, x) for x in ("h1.mp4", "deep.mp4", "same.mp4"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=180x320:r=24:d=20", "-pix_fmt", "yuv420p", a], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-vf", "drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:"
                    "enable='between(t,4,8)+between(t,12,16)'", "-pix_fmt", "yuv420p", b], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-vf", "drawbox=x=0:y=280:w=iw:h=40:color=white:t=fill",   # (a caption band)
                    "-pix_fmt", "yuv420p", c], check=True)
    sh = projects.deep_share(a, 0.0, 20.0, b, 0.0, 20.0)
    assert 0.4 <= sh <= 0.55, sh                                                     # 8 of the 17 s body: ~47 %
    assert projects.deep_share(a, 0.0, 20.0, c, 0.0, 20.0) == 0.0                     # other captions alone: no difference


def test_launch_note_flags_fingerprint():
    """How to launch (plan, run report, ads.csv notes); a deep remix under 35 % different frames is flagged (soft), never 'body
    differs'; its ledger fingerprint carries its clips."""
    import make_batch
    import multiplier as M
    hooks = [dict(hook=f"H{i}", kind=k, name=f"n_H{i}") for i, k in enumerate(["cold"] * 3 + ["opener"] * 2 + ["proof", "deep", "deep"], 1)]
    assert M.launch_note([dict(id="P01", hooks=hooks)]) == ("How to launch: one ad set per project; H1-H6 are hook tests of one ad "
                                                            "(keep the best opening); the deep remixes (H7, H8) count as separate ads.")
    assert M.launch_note([dict(id="P01", hooks=hooks[:6])]) == ""
    two = M.launch_note([dict(id="P01", hooks=hooks), dict(id="P02", hooks=hooks[:5] + hooks[6:7])])
    assert "P01: H1-H6" in two and "P02: H1-H5" in two
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "videos"))
        for h in hooks:
            open(os.path.join(d, "videos", h["name"] + ".mp4"), "w").close()
        p = dict(projects=[dict(id="P01", hooks=hooks)])
        rows = {h["name"]: dict(problems=[], ok=True) for h in hooks}
        sheet = dict(project="P01", body_match={"H2": 3.0, "H6": 12.0}, deep_share={"H7": 0.2, "H8": 0.44})
        make_batch.body_flags(d, p, [sheet], rows)
        assert rows["n_H7"]["problems"] and rows["n_H7"]["problems"][0].startswith(make_batch.DEEP_CLOSE)
        assert not rows["n_H8"]["problems"] and rows["n_H2"]["ok"]
        assert rows["n_H6"]["problems"][0].startswith(make_batch.BODY_DIFF)
    a = make_batch.fp_line(dict(kind="deep", hook_text="Why is it 50% off?", proof_clips=["1abc", "1def"]))
    assert a != make_batch.fp_line(dict(kind="deep", hook_text="Why is it 50% off?", proof_clips=["1xyz"])) and "[deep" in a


def test_burned_captions_no_proof():
    import multiplier
    key = "raw198_H5"
    e = json.load(open(multiplier.BANK))["winner_raws"][key]
    spec = dict(raw=e["id"], start=0.0, end=None, cut=[], insert_at=e["edit"]["insert_at"], offer_word="50", burned_captions=True)
    mv = multiplier.versions(key, spec, n=6, seed=2, product="Hobo Bag", sent={})
    assert not any(v["kind"] in ("proof", "deep") for v in mv["versions"])
    assert any("burned-in captions" in w for w in mv["warnings"])


if __name__ == "__main__":
    d = tempfile.mkdtemp(prefix="test_mult_")
    ws = make_media(d)
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for n, f in tests:
        f(*((d, ws) if f.__code__.co_argcount == 2 else ()))
        print("ok", n)
    print(f"all passed ({len(tests)}/{len(tests)})")
