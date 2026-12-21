#!/usr/bin/env python3
"""Facebook results of the AI agent's ads, for the ads dashboard (ads_dashboard.py --fb).

The numbers come from Meta's Ads Manager through the read-only Higgsfield Meta connection (meta_insights get), which only a
Claude session can call, so the session saves two tab-separated files and this script turns them into one JSON:

  months TSV   one line a month, account level, filtered to our ads (ad.name CONTAIN "LC_26"), time_increment monthly:
               YYYY-MM  spend  impressions  clicks  purchases  purchase_value
  ads TSV(s)   one line an ad, level ad, same filter, sorted by spend (the top 300 cover ~98% of the spend):
               ad_name  spend  impressions  clicks  purchases  purchase_value

  python3 pipeline/fb_results.py --months months.tsv --ads p1.tsv p2.tsv p3.tsv --updated 2026-12-20 --out fb.json
  python3 pipeline/ads_dashboard.py --drive --fb fb.json
"""
import argparse, json
from pathlib import Path


def rows(path):
    out = []
    for ln in Path(path).read_text().splitlines():
        if not ln.strip():
            continue
        f = ln.split('\t')
        if len(f) != 6:
            raise SystemExit(f'{path}: 6 tab-separated fields expected: {ln!r}')
        out.append([f[0].strip()] + [round(float(x or 0), 2) for x in f[1:]])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--months', required=True)
    ap.add_argument('--ads', nargs='+', required=True)
    ap.add_argument('--updated', required=True, help='last day the numbers cover, YYYY-MM-DD')
    ap.add_argument('--currency', default='AUD')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    months = [dict(m=r[0], s=r[1], i=int(r[2]), c=int(r[3]), p=int(r[4]), v=r[5]) for r in rows(a.months)]
    ads = {}
    for r in (r for p in a.ads for r in rows(p)):      # the same name can run in several ad sets: add them up
        t = ads.setdefault(r[0], [0, 0, 0, 0, 0])
        for k in range(5):
            t[k] = round(t[k] + r[k + 1], 2)
    data = dict(updated=a.updated, currency=a.currency, months=months, ads=[[n] + v for n, v in ads.items()])
    Path(a.out).write_text(json.dumps(data, separators=(',', ':')))
    print(json.dumps(dict(months=len(months), ads=len(ads), spend=round(sum(m['s'] for m in months), 2),
                          listed_spend=round(sum(v[0] for v in ads.values()), 2))))


if __name__ == '__main__':
    main()
