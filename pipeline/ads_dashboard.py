#!/usr/bin/env python3
"""Build the Libra Cases ads dashboard (one static HTML page) from the ad tracker.

Reads the ad tracker (the Drive sheet the media buyer launches from, pipeline/tracker.py): one row per static,
per video project (its hook versions) and per single video. Rows marked Skip are left out. Each ad keeps its
tracker fields (date, batch, link, script, status, launched / Meta status / insights) so the page shows every ad,
the totals, ads per month, per product and per batch. The product of a batch comes from the batch ledger on
every branch (else from the file name).

    python3 pipeline/ads_dashboard.py --out DIR/index.html [--no-fetch]

The page is pipeline/dashboard_template.html with the data put in. An ad = one static image or one video file
(a video project of 4 hook versions = 4 ads); a moving version of a static is listed but not counted again.
"""
import argparse, collections, datetime as dt, json, re, subprocess, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = 'pipeline/data/batch_ledger.json'
TEMPLATE = ROOT / 'pipeline' / 'dashboard_template.html'
HL = re.compile(r'HYPERLINK\("([^"]+)"\s*,\s*"([^"]*)"\)')


def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True).stdout


def ledger_info(fetch=True):
    """{batch id: ledger row} from the batch ledger on every remote branch (for each batch's product)."""
    if fetch:
        subprocess.run(['git', '-C', str(ROOT), 'fetch', '-q', 'origin', '+refs/heads/*:refs/remotes/origin/*'],
                       capture_output=True)
    refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/').split() + ['HEAD']
    info = {}
    for r in refs:
        try:
            d = json.loads(git('show', f'{r}:{LEDGER}'))
        except Exception:
            continue
        for b in d.get('batches', []):
            rev = b.get('rev') or 1
            info[b['id'] + (f'r{rev}' if rev > 1 else '')] = b
    return info


def cell(v):
    s = '' if v is None else str(v).strip()
    return '' if s == 'None' else s


def link(v):
    m = HL.search(cell(v))
    return (m.group(1), m.group(2)) if m else ('', '')


def drive_id(url):
    m = re.search(r'/file/d/([A-Za-z0-9_-]+)', url) or re.search(r'[?&]id=([A-Za-z0-9_-]+)', url)
    return m.group(1) if m else ''


def folder_id(url):
    m = re.search(r'/folders/([A-Za-z0-9_-]+)', url)
    return m.group(1) if m else ''


def first_video(du, tok, fid, cache={}):
    """The H1 (else first) video file in a video project's folder: its preview stands for the project."""
    if fid in cache:
        return cache[fid]
    q = urllib.parse.quote(f"'{fid}' in parents and trashed=false and mimeType contains 'video/'")
    try:
        with du.api('GET', f'https://www.googleapis.com/drive/v3/files?q={q}&fields=files(id,name)&pageSize=50'
                           '&supportsAllDrives=true&includeItemsFromAllDrives=true', tok) as r:
            fs = sorted(json.load(r).get('files', []), key=lambda f: ('_H1' not in f['name'], f['name']))
    except Exception:
        fs = []
    cache[fid] = fs[0]['id'] if fs else ''
    return cache[fid]


def ads(fetch=True):
    sys.path.insert(0, str(ROOT / 'pipeline'))
    import tracker as t
    du, tok = t.token()
    _, keyed, _ = t.read_tracker(t.export(du, tok, t.load_cfg()['sheet_id']))
    led = ledger_info(fetch)
    by_batch = collections.defaultdict(list)
    for key, r in keyed.items():
        by_batch[key.split('|', 1)[0]].append((key.split('|', 1)[1], r))
    out = []
    for bid, items in by_batch.items():
        names = [n for n, _ in items if not re.fullmatch(r'P\d+', n)]
        bprod = (led.get(bid) or {}).get('product') or ''
        for name, r in items:
            status = cell(r.get('Status'))
            if status.startswith('\u26d4'):                      # Skip: not an ad
                continue
            d = r.get('Date')
            if isinstance(d, dt.datetime):
                d = d.date()
            if not isinstance(d, dt.date):
                continue
            proj = cell(r.get('Project'))
            if re.fullmatch(r'P\d+', name):
                m = re.search(r'(\d+) hooks?', proj)
                kind, count = 'P', int(m.group(1)) if m else 1
            elif 'motion video' in proj:
                kind, count = 'M', 0
            elif re.search(r'(?:^|_)V\d+', name):
                kind, count = 'V', 1
            elif re.search(r'(?:^|_)S\d+', name):
                kind, count = 'S', 1
            else:
                continue
            url, _ = link(r.get('Link'))
            su, _ = link(r.get('Script'))
            script = '' if su else cell(r.get('Script'))
            label = re.sub(rf'^{re.escape(bid)}\s*', '', proj).strip() or name
            if kind == 'P':
                product = bprod or (t.product_of(names[0], '') if names else '')
            else:
                product = t.product_of(name, bprod)
            if not product or product == 'Mixed':
                product = bprod or 'Other'
            out.append(dict(b=bid, d=d.isoformat(), k=kind, c=count, n=label, f=name if kind != 'P' else '',
                            p=product, t=cell(r.get('Holiday')), u=url, id=drive_id(url) if kind in 'SVM' else first_video(du, tok, folder_id(url)),
                            sc=script[:400], su=su, st=status, l=cell(r.get('Launched (Meta)')),
                            ms=cell(r.get('Meta status')), i=cell(r.get('Insights'))))
    out.sort(key=lambda a: (a['d'], int(re.search(r'\d+', a['b']).group()), a['b'], a['n']), reverse=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--no-fetch', action='store_true')
    a = ap.parse_args()
    rows = ads(not a.no_fetch)
    if not rows:
        sys.exit('no ads found in the tracker')
    data = json.dumps(dict(today=dt.date.today().isoformat(), ads=rows), separators=(',', ':')).replace('</', '<\\/')
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(TEMPLATE.read_text().replace('__DATA__', data))
    print(json.dumps(dict(out=a.out, rows=len(rows), ads=sum(r['c'] for r in rows),
                          batches=len({r['b'] for r in rows}))))


if __name__ == '__main__':
    main()
