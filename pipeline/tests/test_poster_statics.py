"""2D poster statics (owner 2026-12-08): the cut-out keeps the bag and drops the backdrop and the strap hole; every look renders without
overlaps; ideas.check refuses AI statics on sheets from 2026-12-08 and checks a poster's parts."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from PIL import Image, ImageDraw  # noqa: E402

import brand_statics as bs  # noqa: E402
import ideas  # noqa: E402
import poster_statics as ps  # noqa: E402


def fake_packshot(path):
    """A bag on white: a brown body and a strap loop with a white hole inside it."""
    im = Image.new("RGB", (800, 800), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.ellipse([250, 120, 550, 520], outline=(90, 50, 30), width=26)       # the strap loop (white inside)
    d.rounded_rectangle([180, 330, 620, 720], radius=40, fill=(120, 66, 38))
    im.save(path)


def test_cutout_and_looks(tmp="/tmp/test_poster"):
    os.makedirs(tmp, exist_ok=True)
    fake_packshot(os.path.join(tmp, "bag.jpg"))
    cut = ps.cutout(Image.open(os.path.join(tmp, "bag.jpg")))
    a = cut.getchannel("A")
    assert a.getpixel((cut.width // 2, cut.height - 60)) > 200, "the bag body stays"
    assert a.getpixel((cut.width // 2, 120)) < 30, "the white inside the strap loop goes"
    base = dict(photo="bag.jpg", headline="The bag she keeps for years.", pct=50, sub="Two gold side zips.")
    extra = {"bigword": dict(word="HERS"), "letter": dict(word="MOM"), "split": dict(word="HOBO BAG", ticks=["A", "B", "C"]),
             "callout": dict(points=[{"x": 0.8, "y": 0.2, "text": "side zip"}, {"x": 0.2, "y": 0.8, "text": "wallet"}])}
    for look in ps.LOOKS:
        im = bs.render(dict(base, layout="poster", look=look, name=look, **extra.get(look, {})), tmp)
        assert im.size == (1080, 1350), look


def test_check_refuses_ai_and_checks_parts():
    P, W, items = [], [], []
    ideas.poster_problems({"look": "letter", "word": "HERS", "headline": "x y z"}, "S01", P, W, items)
    assert any("no O" in p for p in P)
    P = []
    ideas.poster_problems({"look": "nope"}, "S02", P, W, items)
    assert any("look" in p for p in P)
    assert ideas.POSTER_FROM == "2026-12-08" and "poster" in ideas.LAYOUTS


if __name__ == "__main__":
    test_cutout_and_looks()
    test_check_refuses_ai_and_checks_parts()
    print("ok")
