#!/usr/bin/env python3
"""Winner RAW rules (2026-12-23, found while preparing raw290 / raw360 / raw368): dated and seasonal lines in a RAW's audio, the
cadence check at a RAW's unpunctuated last word, the offer card on the offer word as a whole token.

  python3 pipeline/tests/test_winner_rules.py      # no network: synthetic transcripts, a tiny local RAW (ffmpeg)
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import compliance  # noqa: E402
import remix  # noqa: E402


def words(text, t0=0.2):
    """Synthetic word timings: 0.3 s a word, 0.5 s after a sentence."""
    out, t = [], t0
    for w in text.split():
        out.append(dict(w=w, s=round(t, 2), e=round(t + 0.28, 2)))
        t += 0.3 + (0.5 if w.endswith((".", "?", "!")) else 0.0)
    return out


def test_dated_raw_lines():
    """Julian 2026-12-07 'no dates' in the RAW audio a version plays: the rulebook's dates pattern + the creator's countdowns
    are claims (category 'dated': the winner is left out until a claim cut removes it); a dated cold open is never used."""
    for t in ("This crazy deal ends tonight.", "Only this week.", "Get it before midnight.", "It's the final night of the sale.",
              "These are the last few hours.", "Order by Dec 20.", "Last day to get yours."):
        assert compliance.dated(t), t
    assert compliance.dated("The sale ends on the first of May.") and compliance.dated("Order before the 30th.")
    for t in ("I've carried it for the last 10 years.", "The last bags she'll ever make.", "Same bag, every day.",
              "Right now they're 50% off.", "Every seam is stitched by her own hands from the first day.",
              "The second time I wore it, everyone asked."):
        assert not compliance.dated(t), t
    ws = words("I love this bag. This crazy deal ends tonight. Grab yours.")
    claims, story = compliance.raw_audit(ws, [[0, 99]])
    assert [c["category"] for c in claims] == ["dated"] and claims[0]["term"].lower() == "ends tonight"
    real = compliance.raw_words
    try:
        compliance.raw_words = lambda key: ws
        cos = [dict(range=[ws[0]["s"] - 0.1, ws[3]["e"] + 0.2], label="I LOVE THIS BAG"),
               dict(range=[ws[4]["s"] - 0.1, ws[8]["e"] + 0.2], label="ENDS TONIGHT"),
               dict(range=[ws[0]["s"] - 0.1, ws[3]["e"] + 0.2], label="LAST DAY")]
        assert [c["label"] for c in compliance.cold_opens("k", cos)] == ["I LOVE THIS BAG"]
    finally:
        compliance.raw_words = real


def test_seasonal_raw_lines():
    """A seasonal RAW line is true only in its season: listed for a human in season, out of season the winner is left out
    (compliance.raw_seasonal -> make_batch unmatched) and a cold open that says it is not used."""
    assert compliance.season_of("Our Christmas sale is on.")[0] == "christmas"
    assert compliance.season_of("The perfect Mother's Day gift.")[0] == "mother's day"
    assert compliance.season_of("Same bag, every day.") is None
    win = compliance.season_of("Our Christmas sale is on.")[2]
    assert compliance.in_season(win, datetime.date(2026, 12, 23)) and not compliance.in_season(win, datetime.date(2027, 1, 15))
    assert compliance.in_season(("12-20", "01-10"), datetime.date(2027, 1, 3))          # a window over New Year
    ws = words("Our Christmas sale is on. This bag has a hidden pocket.")
    claims, story = compliance.raw_audit(ws, [[0, 99]])
    assert not claims and story[0]["category"] == "seasonal" and story[0]["season"] == "christmas"
    real_w, real_in = compliance.raw_words, compliance.in_season
    try:
        compliance.raw_words = lambda key: ws
        edit = dict(start=0.0, end=None, cut=[], insert_at=None)
        for day, inside in ((datetime.date(2026, 12, 23), True), (datetime.date(2027, 2, 1), False)):
            sea = compliance.raw_seasonal("k", edit, dur=20.0, today=day)
            assert len(sea) == 1 and sea[0]["in_season"] is inside
            compliance.in_season = lambda w, today=None, _d=day: real_in(w, _d)
            cos = compliance.cold_opens("k", [dict(range=[ws[0]["s"] - 0.1, ws[4]["e"] + 0.2], label="CHRISTMAS SALE")])
            assert bool(cos) is inside
            notes = compliance.raw_human_notes("k", edit, 20.0)
            assert any("needs a human" in n and "christmas" in n for n in notes)
            compliance.in_season = real_in
    finally:
        compliance.raw_words, compliance.in_season = real_w, real_in


def test_cadence_last_word_unpunctuated():
    """A RAW whose last word has no final punctuation (raw360): its end is the recording's end, never an IndexError."""
    ws = words("This is the bag. You will love it")
    probs = remix.cadence(ws, ws[4]["s"] - 0.1, ws[-1]["e"] + 0.3)
    assert probs == []
    assert remix.remix_cadence(dict(start=0.0, end=None, cut=[[ws[3]["e"] + 0.2, ws[4]["s"] - 0.1]]), ws, ws[-1]["e"] + 0.5) == []
    # a piece that ends at an unpunctuated word in the middle is still a problem (and still no crash)
    probs = remix.cadence(ws, 0.0, ws[5]["e"] + 0.02)
    assert probs and "goes on" in probs[0]


def test_offer_whole_token():
    """The offer card anchors to the offer word as a whole token: '50' is '50', '50%' or 'fifty', never '4,500' or '150'."""
    for w, ok in (("50", True), ("50%", True), ("50%,", True), ("fifty", True), ("4,500", False), (",500", False), ("150", False),
                  ("$50", False)):
        assert remix.offer_hit(w, "50") is ok, w
    assert remix.offer_hit("deal.", "deal") and not remix.offer_hit("ideal", "deal")
    d = tempfile.mkdtemp(prefix="test_offer_")
    said = "I paid 4,500 for my last bag. This one is so much better. Right now it's 50% off. Get yours."
    ws = words(said)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=108x192:r=24:d=16", "-f", "lavfi", "-i",
                    "sine=f=220:d=16", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    os.path.join(d, "raw.mp4")], check=True)
    json.dump(ws, open(os.path.join(d, "raw_words.json"), "w"))
    spec = dict(raw="raw.mp4", offer_word="50", offer_after=0.0, offer_title="50% OFF", offer_sub="+ FREE WALLET")
    fifty = next(w for w in ws if w["w"].startswith("50"))
    assert remix.offer_raw_time(spec, ws, 16.0) == fifty["s"]
    _, _, ov, _, _ = remix.build(spec, d, {})
    card = next(o for o in ov if o["type"] == "offer")
    assert abs(card["at"] - (fifty["s"] - 0.2)) < 0.01, (card, fifty)


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for n, f in tests:
        f()
        print("ok", n)
    print(f"all passed ({len(tests)}/{len(tests)})")
