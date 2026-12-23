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
    mv = multiplier.versions(key, spec, n=8, seed=1, product="Hobo Bag", h1=spec["cold_open"], sent={})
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
            assert "workshop" not in " ".join(w["w"] for c in s["cutaways"] for w in ws
                                               if c["at"] <= w["s"] < c["at"] + c["dur"])   # 'closing my workshop' is no zip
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


def test_burned_captions_no_proof():
    import multiplier
    key = "raw198_H5"
    e = json.load(open(multiplier.BANK))["winner_raws"][key]
    spec = dict(raw=e["id"], start=0.0, end=None, cut=[], insert_at=e["edit"]["insert_at"], offer_word="50", burned_captions=True)
    mv = multiplier.versions(key, spec, n=6, seed=2, product="Hobo Bag", sent={})
    assert not any(v["kind"] == "proof" for v in mv["versions"])
    assert any("burned-in captions" in w for w in mv["warnings"])


if __name__ == "__main__":
    d = tempfile.mkdtemp(prefix="test_mult_")
    ws = make_media(d)
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for n, f in tests:
        f(*((d, ws) if f.__code__.co_argcount == 2 else ()))
        print("ok", n)
    print(f"all passed ({len(tests)}/{len(tests)})")
