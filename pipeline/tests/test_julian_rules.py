"""Julian 2026-12-07 (PLAYBOOK 4s): no dates, US English, no static we already ran, the end card's offer is the product's own %."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import ledger  # noqa: E402


def _ban(rid):
    R = json.load(open(os.path.join(os.path.dirname(HERE), "data", "rulebook.json")))
    return re.compile(next(r["rx"] for r in R["banned"]["rules"] if r["id"] == rid), re.I)


def test_no_dates():
    rx = _ban("dates")
    for t in ("Sale ends 30 Nov", "order by 14 Dec", "Christmas Eve is tomorrow", "until the thirtieth of November", "Ends Sunday",
              "It ends tonight.", "Dec 24 only"):
        assert rx.search(t), t
    for t in ("Black Friday prices", "Cyber Monday", "The first myth: a crossbody", "Fifty percent off right now", "One snap, one hand."):
        assert not rx.search(t), t


def test_us_english():
    rx = _ban("us_english")
    for t in ("For Mum", "Which colour are you?", "your favourite bag", "organised inside", "a cosy evening", "jewellery box"):
        assert rx.search(t), t
    for t in ("For Mom", "Which color are you?", "the Hobo Bag in Grey", "organized inside", "a cozy evening", "jewelry box"):
        assert not rx.search(t), t


def test_a_fixed_design_static_runs_once_per_product():
    d = {"batches": [{"n": 50, "date": "2026-11-15", "product": "Vintage Bag", "status": "uploaded",
                      "ads": [{"name": "S09", "fp": "s|colours||which colour are you?"}]}]}
    p = os.path.join(HERE, "_tmp_ledger.json")
    json.dump(d, open(p, "w"))
    try:
        hits = ledger.repeats("Vintage Bag", {"S11": "s|colours||which color is hers?", "S01": "s|ad|AS01.png|a new line"}, p=p)
    finally:
        os.remove(p)
    assert [n for n, _ in hits] == ["S11"], hits


def test_the_end_card_shows_the_products_own_percent():
    src = open(os.path.join(os.path.dirname(HERE), "make_batch.py")).read()
    assert 'end_offer=(f"{pct}% OFF" if pct else (camp or {}).get("end_pill"))' in src
    assert "STATICS_FROM_FOOTAGE = False" in src


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            try:
                f()
                print("ok  ", k)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", k, type(e).__name__, e)
    print(f"{fails} failed" if fails else "all passed")
    sys.exit(1 if fails else 0)
