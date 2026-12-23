#!/usr/bin/env python3
"""The rulebook (owner 2026-11-05): the playbook checker on hooks / lines / ad copy, the footage / caption blocker (shotmatch.verify,
shotmatch.audit, storyboard.match_pick), the presenter count per batch and the weekly review (ingest, report, add, set).

  python3 pipeline/tests/test_playbook.py      # no network: temp files only; the real rulebook is read, never written
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import ideas  # noqa: E402
import playbook_check as pc  # noqa: E402
import shotmatch as sm  # noqa: E402


def ids(msgs):
    return {m[len("playbook "):].split(":")[0] for m in msgs}


def lint1(t, role="hook", **k):
    return pc.lint([dict(where="x", text=t, role=role, type=k.pop("type", None))], **k)


def test_hooks():
    P, W = lint1("Meet the bag everyone is talking about")
    assert {"meet_intro", "social_proof_invented", "hook_generic"} <= ids(P), P
    P, W = lint1("Still digging for your keys at the front door?", type="question")
    assert not P, P
    P, _ = lint1("Selling out fast, so grab yours.")
    assert "scarcity_invented" in ids(P)
    P, _ = lint1("Three reasons your keys sink to the bottom.", numbered=0)
    assert "count_delivered" in ids(P), P
    P, _ = lint1("Three reasons your keys sink to the bottom.", numbered=3)
    assert "count_delivered" not in ids(P)
    P, _ = lint1("Your keys have their own pocket now", type="question")
    assert "hook_type" in ids(P)
    P, _ = lint1("Where do your keys go when you pack tonight?", old_hooks=["Where do your keys go on a long day?"])
    assert "opener_reuse" in ids(P), P
    _, W = lint1("Her keys are at the bottom of the bag again.")
    assert "hook_third_person" in ids(W)


def test_lines_and_copy():
    P, _ = lint1("Sarah carried hers through Rome all summer.", role="chapter")
    assert "invented_customer" in ids(P)
    P, _ = lint1("If you've been pickpocketed before, this is for you.", role="chapter")
    assert "personal_attribute" in ids(P)
    P, _ = lint1("Now only $54.95 for the Hobo Bag", role="headline")
    assert "price_figure" in ids(P), P
    P, _ = lint1("The Hobo Bag with the hidden back pocket, now half price", role="headline")
    assert "copy_length" in ids(P), P
    P, _ = lint1("A verbatim review: best bag ever, selling out!", role="review")
    assert not P                                         # (a customer's own words: compliance.py judges them)


def test_claim_words_need_facts():
    import compliance
    v = compliance.context(ideas.product_of("Vintage Bag"))
    h2 = compliance.context(ideas.product_of("Hobo 2.0"))
    P, _ = lint1("Lockable zips keep your phone safe.", role="chapter", ctx=v)
    assert "claim_lockable" in ids(P), P
    P, _ = lint1("Lockable zips keep your phone safe.", role="chapter", ctx=h2)
    assert "claim_lockable" not in ids(P), P
    P, _ = lint1("The RFID lining blocks card scanners.", role="chapter", ctx=v)
    assert "claim_rfid" in ids(P)


def test_the_rulebook_reads_and_every_regex_compiles():
    R = pc.rules()
    assert R["_banned"] and R["_formulas"] and R["_claims"]
    assert R["kpi"]["hook_rate"]["target"][0] == 0.40 and R["kpi"]["roas"]["good"] >= 2.0
    for f in R["_formulas"]:
        assert pc.formula_of(f["example"]), f"the example of formula {f['id']} does not match it: {f['example']}"
    assert "Hook formulas" in pc.packet_section()


def test_presenters_per_batch():
    assert [ideas.presenters_wanted(n, "2026-11-24") for n in (1, 2, 3, 4, 5)] == [0, 0, 0, 0, 0]   # (paused 2026-11-24: takes look fake)
    assert ideas.presenters_wanted(5, "2026-10-30") == 1              # an older sheet keeps its day's rule


def test_verify_and_audit():
    idx = {"CLIPA": [(2.0, {"strap", "worn"}, "good"), (9.0, {"snap", "handheld"}, "good")]}
    assert sm.verify(sm.shows("CLIPA", 1.0, 2.0, idx=idx), "One hand on the clasp, and it snaps shut.")[0] == "mismatch"
    assert sm.verify(sm.shows("CLIPA", 8.5, 2.0, idx=idx), "One hand on the clasp, and it snaps shut.")[0] == "ok"
    assert sm.verify(sm.shows("CLIPA", 1.0, 2.0, idx=idx), "Out the door on a sunny morning.")[0] == "ok"      # nothing specific
    assert sm.verify(sm.shows("photo.jpg", 0, 2.0, idx=idx), "The clasp snaps shut.")[0] == "unverified"
    assert sm.verify({"pocket", "zip_hand"}, "Smart compartments keep it all in place.")[0] == "ok"          # (ALSO: inside ~ pocket)
    assert "snap" not in sm.wants("Mid-morning, a coffee in one hand.")
    lf = dict(segments=[dict(src="CLIPA", start=1.0, dur=2.0), dict(src="CLIPA", start=8.5, dur=2.0), dict(src="talk/P01_c1.mp4", start=0, dur=2)],
              transcript=[dict(w="The", s=0.1, e=0.3), dict(w="clasp", s=0.3, e=0.8), dict(w="snaps", s=0.9, e=1.4), dict(w="shut.", s=1.4, e=1.9),
                          dict(w="Snap", s=2.2, e=2.6), dict(w="it", s=2.6, e=2.8), dict(w="shut.", s=2.8, e=3.4), dict(w="clasp", s=4.2, e=4.6)])
    rows = sm.audit(lf, idx=idx)
    assert [r["verdict"] for r in rows] == ["mismatch", "ok"], rows                # (the presenter's take is never judged)
    bad, _ = sm.audit_lines(rows)
    assert bad and bad[0].startswith("shot mismatch: 0.0s")


def test_render_swaps_a_pick_that_does_not_show_its_words():
    import storyboard as sb
    real = sm.moment_index
    sm.moment_index = lambda path=None: {"A": [(2.0, {"strap"}, "good")], "B": [(5.0, {"snap"}, "good")]}
    try:
        gp, spare = ["A", 1.0, 1.0], ["B", 4.0, 1.0]
        alt, lst = sb.match_pick(gp, "The clasp snaps shut with one hand.", 2.0, [[spare]])
        assert alt is spare and lst is not None
        alt, lst = sb.match_pick(gp, "Out the door in the morning.", 2.0, [[spare]])
        assert alt is gp and lst is None
    finally:
        sm.moment_index = real


def test_weekly_review_round_trip():
    import weekly_review as wr
    d = tempfile.mkdtemp()
    real = (wr.PERF, wr.RULEBOOK, wr.REVIEWS)
    try:
        wr.PERF, wr.RULEBOOK, wr.REVIEWS = os.path.join(d, "perf.json"), os.path.join(d, "rb.json"), os.path.join(d, "reviews")
        shutil.copy(pc.RULEBOOK, wr.RULEBOOK)
        f = os.path.join(d, "meta.csv")
        open(f, "w").write("Ad name,Amount spent (USD),Impressions,3-second video plays,ThruPlays,Link clicks,Purchases,Purchases conversion value\n"
                           "LC_261102_HoboBag_BlackFriday_B030_P01_H2_packtonight,50,4000,1800,400,160,2,190\n"
                           "LC_261102_HoboBag_BlackFriday_B030_P01_H3_packtonight,40,3000,600,90,60,0,0\n"
                           "Someone else's ad,10,900,10,1,1,0,0\n")
        rows = wr.ingest(f, "2026-11-02")
        assert len(rows) == 2 and rows[0]["hook_rate"] == 0.45 and rows[0]["hold_rate"] == 0.1 and rows[0]["hook"] == "H2" and rows[0]["batch"] == "B030"
        md = wr.report("2026-11-02")
        assert "hook WINS" in md and "hook loses" in md and os.path.exists(os.path.join(wr.REVIEWS, "2026-11-02.md"))
        wr.add("ban", "treat yourself", why="test", level="soft")
        wr.set_value("kpi.hook_rate.good", "0.42", why="test")
        R = json.load(open(wr.RULEBOOK))
        assert R["kpi"]["hook_rate"]["good"] == 0.42 and R["banned"]["rules"][-1]["id"] == "treat_yourself" and len(R["changelog"]) >= 3
    finally:
        wr.PERF, wr.RULEBOOK, wr.REVIEWS = real
        shutil.rmtree(d, ignore_errors=True)


HUMAN_BANS = {"watch_command", "unlike_most", "truth_about", "rhetorical_question_opener", "look_at_this_one", "heres_why_opener",
              "colon_in_hook", "ai_opener", "not_just_a_bag", "whether_you", "ai_vocabulary", "you_deserve", "youll_ever_need",
              "stacked_fragments", "for_the_woman_who", "designed_for"}       # owner 2026-12-23: hooks that read as AI


def winner_openings():
    """The real winners' openings: every cold open line and label of clip_bank.json winner_raws, the first two sentences of every
    winner transcript, the account's winning ad names."""
    import glob
    import re
    data = os.path.join(HERE, "..", "data")
    out = []
    for k, v in json.load(open(os.path.join(data, "clip_bank.json")))["winner_raws"].items():
        for c in (v.get("edit") or {}).get("cold_opens") or []:
            out += [(k, x) for x in (c.get("line"), c.get("label")) if x]
    for f in sorted(glob.glob(os.path.join(data, "transcripts", "*_words.json"))):
        d = json.load(open(f))
        ws = d.get("words") if isinstance(d, dict) else d
        t = " ".join((w.get("word") or w.get("w") or w.get("text") or "") if isinstance(w, dict) else str(w[0]) for w in ws)
        t = re.sub(r"\s+([,.?!%])", r"\1", re.sub(r"\s+", " ", t)).replace(" '", "'").replace(" -", "-")
        out += [(os.path.basename(f), s) for s in re.split(r"(?<=[.?!])\s+", t.strip())[:2]]
    out += [("ad name", t) for t in ("The Bag Your Daughter Won't Give Back", "Don't Pay Full Price. It's 50% Off.", "The Most Organized Bag Yet",
                                     "Five Reasons to Travel With This Bag", "Four Reasons Not to Buy This", "50% Off, No Code Needed",
                                     "Yes, the zip locks.", "This is the most organized bag I've ever owned.")]
    return out


def test_human_hooks():
    """Owner 2026-12-23 ('very Claude kind of hooks'): the AI-copywriter hooks of B076-B078 are refused, the real winners' openings
    and every hook of data/hook_library.json pass the new bans, the library's 'any' story hooks pass the whole hook check."""
    R = json.load(open(pc.RULEBOOK))
    assert HUMAN_BANS <= {r["id"] for r in R["banned"]["rules"]}, "the 2026-12-23 hook bans are missing from rulebook.json"
    for t in ("Watch two gold zips clip together on one of my last bags.", "Unlike most security bags, this one looks good at dinner.",
              "Before you write off security bags, look at this one.", "The truth about looking expensive: soft leather and gold zips.",
              "Think a bag needs a designer name to look expensive?", "Watch your cards slip into a lining that blocks card scanners.",
              "Thought a safe bag had to look like travel gear?", "Car, cafe, shops, home: one bag, and everything stays in its place.",
              "Here's why this small bag feels so organized inside.", "If your wallet always sinks to the bottom, look at this bag.",
              "Ever wonder who makes the bag you carry every day?", "Before you fly home, check the back of this bag.",
              "It's not just a bag, it's your everyday companion.", "Ready to ditch the messy tote?"):
        P, _ = lint1(t)
        assert ids(P) & HUMAN_BANS, (t, P)
    for where, t in winner_openings():
        P, W = lint1(t)
        assert not (ids(P + W) & HUMAN_BANS), (where, t, P + W)
    for t in ("Okay, feel how soft this is.", "Mom, where did you get that bag?", "POV: your keys finally have a home.",
              "Before you buy one of my bags, I need to warn you about something.", "Packed train at 8:15. Where's your phone?"):
        P, W = lint1(t)
        assert not (ids(P + W) & HUMAN_BANS), (t, P + W)
    import compliance
    import footage_index
    lib = json.load(open(os.path.join(HERE, "..", "data", "hook_library.json")))
    hooks = lib["hooks"]
    names = ["Hobo Bag", "Hobo 2.0", "Vintage Bag", "Hobo Bag 3-Piece Set", "Slouchy Soft 3-Piece Set"]
    ctx = {n: compliance.context(ideas.product_of(n)) for n in names}
    assert len(hooks) >= 60 and len({h["id"] for h in hooks}) == len(hooks) and len({h["text"].lower() for h in hooks}) == len(hooks)
    assert sum(1 for h in hooks if h["source"].startswith(("raw", "c9_V2", "testi", "vin_"))) >= 20      # the real openings first
    for h in hooks:
        assert {"id", "text", "pattern", "source", "products", "picture", "voice", "use"} <= set(h), h
        assert h["voice"] in ("creator", "any") and h["pattern"] in lib["patterns"] and set(h["use"]) <= \
            {"story", "closer", "label", "static", "raw", "brief"}, h
        assert set(h["picture"]) <= set(footage_index.TAGS) | {"handheld"}, h
        P, W = lint1(h["text"])
        assert not (ids(P + W) & HUMAN_BANS), (h["id"], h["text"], P + W)
        if h["voice"] != "any":
            continue
        for n in (names if h["products"] == ["any"] else h["products"]):
            nums = [int(m.group(1)) if m.group(1).isdigit() else compliance.ONES[m.group(1).lower()]
                    for m in compliance.COUNT_WORD.finditer(h["text"])]       # ('Four reasons ...': the video's own count)
            assert not compliance.check([h["text"]], ctx=ctx[n], allowed_numbers=nums), (h["id"], n)
            for role in {"story": "hook", "closer": "hook", "label": "label", "static": "static"}.keys() & set(h["use"]):
                P, _ = lint1(h["text"], role={"story": "hook", "closer": "hook"}.get(role, role), ctx=ctx[n])
                assert not P, (h["id"], n, role, P)
        if "story" in h["use"]:
            assert not ideas.PRICE_WORDS.search(h["text"]) and not ideas.CTA_WORDS.search(h["text"]), h
            assert h["picture"][0] in ideas.PROOF_TAGS | ideas.PEOPLE_TAGS, h      # (ideas.check: a hook opens on the bag doing something)


def test_scene_openers():
    """data/scene_openers.json (the multiplier's opener versions, the strategist's opening scenes): the shape the multiplier reads,
    lines of at most 8 words true for anyone and clean for every product named, 5+ eligible library clips per product."""
    import re
    import compliance
    rows = json.load(open(os.path.join(HERE, "..", "data", "clip_index.json")))
    ops = json.load(open(os.path.join(HERE, "..", "data", "scene_openers.json")))
    lib_products = ["Hobo Bag", "Hobo 2.0", "Vintage Bag", "Slouchy"]          # (clip_index.json's names: what the multiplier matches)
    ctx = {n: compliance.context(ideas.product_of(n)) for n in lib_products}
    assert 15 <= len(ops) <= 25 and len({o["id"] for o in ops}) == len(ops)

    def clips(product, tags):
        n = 0
        for r in rows:
            try:
                w, h, d = int(r.get("width") or 0), int(r.get("height") or 0), float(r.get("duration") or 0)
            except (TypeError, ValueError):
                continue
            if (r.get("product") == product and r.get("usable") == "yes" and r.get("faces") == "none" and r.get("text") in (None, "", "none")
                    and min(w, h) >= 720 and h >= w and d >= 2.5 and not re.search(r"\bRAW\b|Concept \d|Creative Delivery|Kate Creatives", r.get("path") or "")
                    and any(m.get("q", "good") == "good" and set(tags) <= set(m.get("tags") or ()) for m in r.get("moments") or [])):
                n += 1
        return n
    for o in ops:
        assert set(o) == {"id", "scene", "tags", "lines", "products"}, o
        assert 2 <= len(o["lines"]) <= 3 and o["tags"] and o["scene"], o
        prods = lib_products if o["products"] == ["any"] else o["products"]
        assert set(prods) <= set(lib_products), o
        for p in prods:
            assert clips(p, o["tags"]) >= 5, (o["id"], p, o["tags"])
        for ln in o["lines"]:
            assert len(ln.split()) <= 8 and not re.search(r"\b(?:i|i'm|i've|i'd|my|me|mine)\b", ln, re.I), (o["id"], ln)
            P, W = lint1(ln)
            assert not (ids(P + W) & HUMAN_BANS), (o["id"], ln, P + W)
            for p in prods:
                assert not compliance.check([ln], ctx=ctx[p]), (o["id"], p, ln)


TESTS = [test_hooks, test_lines_and_copy, test_claim_words_need_facts, test_the_rulebook_reads_and_every_regex_compiles,
         test_presenters_per_batch, test_verify_and_audit, test_render_swaps_a_pick_that_does_not_show_its_words, test_weekly_review_round_trip,
         test_human_hooks, test_scene_openers]


def main():
    bad = 0
    for t in TESTS:
        try:
            t()
            print("ok  ", t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print("FAIL", t.__name__, type(e).__name__, e)
    print(f"all passed ({len(TESTS)}/{len(TESTS)})" if not bad else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
