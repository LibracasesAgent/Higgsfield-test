#!/usr/bin/env python3
"""Tests of the strategist step (ideas.py): the sheet check, the sheet -> scripts conversion, the concept static layout.

  python3 pipeline/tests/test_ideas.py      # no network: the committed Black Friday sheet (B014) is the fixture
"""
import copy
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import ideas  # noqa: E402

SHEET = os.path.join(HERE, "..", "recipes", "daily", "2026-10-21", "hobo-bag-b014", "ideas.json")


def sheet():
    return json.load(open(SHEET))


def without_own_batch():
    """The sheet's own batch (B014) is in the novelty log once uploaded: check it against the log as it was before that batch."""
    import novelty
    real = novelty.load

    def load(*a, **k):
        log = copy.deepcopy(real(*a, **k))
        for p_ in log["products"].values():
            p_["batches"] = [b for b in p_.get("batches") or [] if "B014" not in str(b.get("name") or "")]
        return log
    novelty.load = load
    return real


def test_the_committed_sheet_passes_its_own_check():
    """B014's sheet (2026-10-21), checked by the rules of its day: the Black Friday Sale campaign (final sale: no 'easy returns')
    began on 23 October, so today's check would stop its warranty-and-returns lines."""
    import novelty
    real, real_camp = without_own_batch(), ideas.sale_campaign
    ideas.sale_campaign = lambda theme, day=None: real_camp(theme, "2026-10-21")
    try:
        pr = ideas.product_of("Hobo Bag")
        P, W = ideas.check(sheet(), pr, 4, 20, day="2026-10-21")
    finally:
        novelty.load, ideas.sale_campaign = real, real_camp
    P = [x for x in P if "compliance material" not in x]     # (the vegan-leather rule of 2026-11-19 came after this sheet)
    assert not P, P


def test_the_same_sheet_fails_while_the_sale_is_final_sale():
    import novelty
    real, real_camp = without_own_batch(), ideas.sale_campaign
    ideas.sale_campaign = lambda theme, day=None: real_camp(theme, "2026-10-25")
    try:
        P, W = ideas.check(sheet(), ideas.product_of("Hobo Bag"), 4, 20, day="2026-10-25")
    finally:
        novelty.load, ideas.sale_campaign = real, real_camp
    P = [x for x in P if "compliance material" not in x]     # (2026-11-19's rule, checked in test_compliance_material)
    assert P and all("easy returns" in x for x in P), P


def test_compliance_material():
    """Julian + Wouter 2026-11-19: the bags are premium vegan leather: no leather grade, no ageing claim, whatever the source."""
    import compliance
    for bad in ("I use full grain leather, the strongest grade.", "It develops a gorgeous patina the longer you carry it.",
                "Soft leather that only gets better.", "Quality leather that gets better with age.", "It looks better every year."):
        assert any(p["category"] == "material" for p in compliance.check(bad, product="Hobo Bag")), bad
    for ok in ("Soft, water-resistant leather that looks expensive.", "The Hobo Bag in your cart gets better with a second one."):
        assert not any(p["category"] == "material" for p in compliance.check(ok, product="Hobo Bag")), ok


def test_check_stops_a_first_person_script_a_missing_picture_and_a_face():
    pr = ideas.product_of("Hobo Bag")
    s = sheet()
    s["projects"][0]["chapters"][0]["text"] = "I love how my bag keeps everything in one place. Nothing sinks to the bottom."
    s["projects"][1]["chapters"][1]["show"] = []
    s["statics"][0]["scene"]["prompt"] += " A smiling woman looks at the camera, her face in the light."
    s["projects"][2]["hooks"][0]["text"] = " ".join(["word"] * 16)
    P, _ = ideas.check(s, pr, 4, 20)
    txt = "\n".join(P)
    assert "first person" in txt and "show:" in txt and "S01" in txt and "H1: 16 words" in txt, txt
    s2 = sheet()
    s2["statics"][5]["scene"]["prompt"] = s2["statics"][5]["scene"]["prompt"]       # 'no head or face' negations are fine
    assert not any(x.startswith("S06") for x in ideas.check(s2, pr, 4, 20)[0])


def test_check_wants_the_offer_last_and_enough_words():
    pr = ideas.product_of("Hobo Bag")
    s = sheet()
    s["projects"][0]["chapters"][-1]["text"] = "Fifty percent off the Hobo Bag."
    s["projects"][1]["chapters"] = s["projects"][1]["chapters"][:5] + [s["projects"][1]["chapters"][-1]]
    P, _ = ideas.check(s, pr, 4, 20)
    txt = "\n".join(P)
    assert "Tap the link below" in txt and "words in all" in txt, txt


def test_scripts_are_what_make_batch_builds_boards_from():
    pr = ideas.product_of("Hobo Bag")
    sc = ideas.scripts(sheet(), pr, 4)
    assert [x["angle"] for x in sc] == ["packout", "behind", "giftcheck", "fivechecks"]
    s = sc[3]
    assert len(s["alt_hooks"]) == 3 and s["hook"]["text"].startswith("Do not buy a bag")
    assert [c["number"] for c in s["chapters"] if c["number"]] == [1, 2, 3, 4, 5]
    assert s["chapters"][-1]["kind"] == "offer" and s["offer"] and s["offer"]["word"] == "50"
    assert all(c["show"] and 2 <= len(c["shot_kw"]) <= 4 for c in s["chapters"]), [c["shot_kw"] for c in s["chapters"]]
    assert s["numbers"] == [5], s["numbers"]                                         # ('five things': a count the video shows)
    assert 170 <= s["words"] <= 285 and s["from_sheet"]


def test_concept_layout_puts_the_words_in_a_footer_never_on_the_photo():
    import brand_statics as bs
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        Image.new("RGB", (896, 1120), (120, 90, 70)).save(os.path.join(d, "s.png"))      # a plain scene: no face, nothing to find
        a = dict(layout="concept", photo="s.png", size=[1080, 1350], headline="Everything fits.", kicker="BLACK FRIDAY", pct=50)
        im = bs.render(a, d)
        assert im.size == (1080, 1350)
        top = im.crop((0, 0, 1080, 800)).resize((8, 8)).getpixel((4, 4))
        assert abs(top[0] - 120) < 25, top                                               # (the photo's own colour above the footer)
        red = lambda box: sum(1 for px in im.crop(box).getdata() if px[0] > 180 and px[1] < 60 and px[2] < 70)   # noqa: E731  (the offer pill)
        assert red((0, 0, 1080, 1040)) == 0 and red((0, 1040, 1080, 1350)) > 500        # (the words, the pill: only in the footer)
        a2 = dict(a, where="top")
        assert bs.render(a2, d).size == (1080, 1350)
        bare = dict(layout="concept", photo="s.png", size=[1080, 1350])
        assert bs.render(bare, d).size == (1080, 1350)                                   # no words: the photo alone


def test_image_projects():
    """owner 2026-12-15: an image project = one story in 4 different designs, each from its own Pinterest pin; projects unique."""
    import ideas as I
    def st(i, g, look, pin, story="moment", feat="SIDE ZIP"):
        return dict(id=f"S{i:02d}", image_project=g, image_title="t", layout="poster", look=look, ref_pin=pin, story=story, feature=feat,
                    copy=dict(primary_text_1="x"))
    good = [st(1, "I01", "bigword", "a"), st(2, "I01", "letter", "b"), st(3, "I01", "callout", "c"), st(4, "I01", "split", "d"),
            st(5, "I02", "bigword", "e", "gift", ""), st(6, "I02", "paper", "f", "gift", ""), st(7, "I02", "poster", "g", "gift", ""),
            st(8, "I02", "bigpct", "h", "gift", "")]
    P, W = [], []
    I.image_project_problems(good, P, W)
    assert P == [], P
    bad = [dict(x) for x in good]
    bad[1]["look"] = "bigword"                 # two variations with one design
    bad[5]["ref_pin"] = "a"                    # one pin twice
    bad[6]["story"] = "value"                  # a variation with another story
    P = []
    I.image_project_problems(bad, P, [])
    txt = " | ".join(P)
    assert "share the design" in txt and "same Pinterest reference" in txt and "differ in story" in txt, P
    same = [dict(x) for x in good]
    for x in same[4:]:
        x.update(story="moment", feature="SIDE ZIP")
    P = []
    I.image_project_problems(same, P, [])
    assert any("same story as I01" in x for x in P), P
    P = []
    I.image_project_problems(good[:7], P, [])
    assert any("3 statics" in x for x in P), P


if __name__ == "__main__":
    fails = 0
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for k, f in tests:
        try:
            f()
            print("ok  ", k)
        except Exception as e:  # noqa: BLE001
            fails += 1
            import traceback
            traceback.print_exc()
            print("FAIL", k, type(e).__name__, e)
    print("all passed" if not fails else f"{fails} failed", f"({len(tests) - fails}/{len(tests)})")
    sys.exit(1 if fails else 0)
