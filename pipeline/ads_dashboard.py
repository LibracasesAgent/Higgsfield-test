#!/usr/bin/env python3
"""Build the Libra Cases ads dashboard (one static HTML page) from the ad tracker.

Reads the ad tracker (the Drive sheet the media buyer launches from, pipeline/tracker.py): one row per static,
per video project (its hook versions) and per single video. Rows marked Skip are left out. Each ad keeps its
tracker fields (date, batch, link, script, status, launched / Meta status / insights) so the page shows every ad,
the totals, ads per month, per product and per batch. The product of a batch comes from the batch ledger on
every branch (else from the file name).

    python3 pipeline/ads_dashboard.py --out DIR/index.html [--no-fetch]     one file, the data inside
    python3 pipeline/ads_dashboard.py --drive [--no-fetch]                  the live data: rewrites the public JSON file in Drive
    python3 pipeline/ads_dashboard.py --site DIR                            the Vercel page (index.html) that reads that file

The Vercel site (pipeline/data/dashboard.json "site") is one static index.html; it fetches the data from the Drive file
(drive.usercontent.google.com allows cross-site reads of a public file), so a refresh only runs --drive: no redeploy.

The page is pipeline/dashboard_template.html with the data put in. An ad = one static image or one video file
(a video project of 4 hook versions = 4 ads); a moving version of a static is listed but not counted again.
"""
import argparse, collections, datetime as dt, json, re, subprocess, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = 'pipeline/data/batch_ledger.json'
TEMPLATE = ROOT / 'pipeline' / 'dashboard_template.html'
CFG = ROOT / 'pipeline' / 'data' / 'dashboard.json'
ALIAS = {'Hobo Bag 3-Piece Set': '3-Piece Set', 'Slouchy Soft 3-Piece Set': 'Slouchy Set', 'Mixed': 'Several bags'}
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


def project_videos(du, tok, fid, cache={}):
    """The hook versions in a video project's folder, H1 first: [[file id, 'H1 · angle'], ...]."""
    if fid in cache:
        return cache[fid]
    q = urllib.parse.quote(f"'{fid}' in parents and trashed=false and mimeType contains 'video/'")
    try:
        with du.api('GET', f'https://www.googleapis.com/drive/v3/files?q={q}&fields=files(id,name)&pageSize=50'
                           '&supportsAllDrives=true&includeItemsFromAllDrives=true', tok) as r:
            fs = json.load(r).get('files', [])
    except Exception:
        fs = []
    out = []
    for f in fs:
        m = re.search(r'_(H\d+)(?:_([A-Za-z0-9]+))?', f['name'])
        out.append([f['id'], (m.group(1) + (' · ' + m.group(2) if m.group(2) else '')) if m else f['name'].rsplit('.', 1)[0]])
    out.sort(key=lambda v: (int(re.match(r'H(\d+)', v[1]).group(1)) if re.match(r'H\d+', v[1]) else 99, v[1]))
    cache[fid] = out
    return out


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
                product = bprod or 'Several bags'
            product = ALIAS.get(product, product)
            out.append(dict(b=bid, d=d.isoformat(), k=kind, c=count, n=label, f=name if kind != 'P' else '',
                            p=product, t=cell(r.get('Holiday')), u=url, id=drive_id(url) if kind in 'SVM' else ((project_videos(du, tok, folder_id(url)) or [['']])[0][0]),
                            vs=project_videos(du, tok, folder_id(url)) if kind == 'P' else [],
                            sc=script[:400], su=su, st=status, l=cell(r.get('Launched (Meta)')),
                            ms=cell(r.get('Meta status')), i=cell(r.get('Insights'))))
    out.sort(key=lambda a: (a['d'], int(re.search(r'\d+', a['b']).group()), a['b'], a['n']), reverse=True)
    return out


def compact(rows):
    """The data file's rows: empty fields dropped, links that follow from the file / folder id left out."""
    out = []
    for r in rows:
        r = dict(r)
        if r['k'] != 'P' and r['id'] and r['u'].startswith(f"https://drive.google.com/file/d/{r['id']}/"):
            r['u'] = ''
        elif r['k'] == 'P' and folder_id(r['u']):
            r['fo'], r['u'] = folder_id(r['u']), ''
        r['sc'] = r['sc'][:700]
        r.pop('f', None)
        out.append({k: v for k, v in r.items() if v not in ('', None, [])})
    return out


def _norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def fb_block(fb, rows):
    """Facebook results (fb_results.py) matched to the dashboard's rows by the ad name's batch and item
    (LC_261117_..._B052_S05_x -> B052 S05; a video project's hooks add up, with each hook kept under h).
    The first batches' names carry no batch number: their date and product find the batch."""
    keys = {(r['b'], r['n'].split(' ')[0]) for r in rows}
    days = collections.defaultdict(set)
    for r in rows:
        days[r['d'][2:].replace('-', '')].add((r['b'], _norm(r['p'])))
    ads, other = {}, []
    add = lambda t, v: [round(x + y, 2) for x, y in zip(t, v)]
    for name, *v in fb['ads']:
        mi = re.search(r'_([SPV]\d{2})(?:_(H\d))?(?:_|$)', name)
        mb = re.search(r'_(B\d{3}(?:r\d+)?)_', name)
        b = mb.group(1) if mb else None
        if not b and mi:
            f = name.split('_')
            cand = days.get(f[1], set()) if len(f) > 2 else set()
            same = [x for x, pn in cand if pn == _norm(f[2])]
            b = same[0] if len(same) == 1 else (next(iter(cand))[0] if len({x for x, _ in cand}) == 1 else None)
        if not (b and mi and (b, mi.group(1)) in keys):
            other.append([name] + v)
            continue
        e = ads.setdefault(f'{b} {mi.group(1)}', {'t': [0] * 5})
        e['t'] = add(e['t'], v)
        if mi.group(2):
            e.setdefault('h', {})
            e['h'][mi.group(2)] = add(e['h'].get(mi.group(2), [0] * 5), v)
    other.sort(key=lambda x: -x[1])
    return dict(updated=fb['updated'], cur=fb.get('currency', 'AUD'), months=fb['months'], ads=ads, other=other,
                listed=len(fb['ads']), listed_spend=round(sum(x[1] for x in fb['ads']), 2))


def drive_fb():
    """The fb block the live data file has now (kept when a run brings no new Facebook numbers)."""
    cfg = json.loads(CFG.read_text()) if CFG.exists() else {}
    if not cfg.get('data_url'):
        return None
    try:
        import urllib.request
        with urllib.request.urlopen(cfg['data_url'], timeout=60) as r:
            return json.load(r).get('fb')
    except Exception as e:
        print(f'warning: could not read the live fb block: {e}', file=sys.stderr)
        return None


def data_url(fid):
    return f'https://drive.usercontent.google.com/download?id={fid}&export=download'


def push_drive(raw):
    """Create (once: public, in the tracker's Drive folder) or rewrite the dashboard's data file. Returns its id."""
    sys.path.insert(0, str(ROOT / 'pipeline'))
    import tracker as t
    du, tok = t.token()
    cfg = json.loads(CFG.read_text()) if CFG.exists() else {}
    fid = cfg.get('drive_file_id')
    hdr = {'Content-Type': 'application/json'}
    if fid:
        with du.api('PATCH', f'https://www.googleapis.com/upload/drive/v3/files/{fid}?uploadType=media&supportsAllDrives=true',
                    tok, data=raw, headers=hdr) as r:
            json.load(r)
        return fid
    meta = json.dumps(dict(name='Ads dashboard data (made by the pipeline, do not edit).json', mimeType='application/json',
                           parents=[t.load_cfg()['folder']])).encode()
    boundary = 'libraDash7f3a'
    body = (f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'.encode() + meta +
            f'\r\n--{boundary}\r\nContent-Type: application/json\r\n\r\n'.encode() + raw + f'\r\n--{boundary}--'.encode())
    with du.api('POST', 'https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true&fields=id',
                tok, data=body, headers={'Content-Type': f'multipart/related; boundary={boundary}'}) as r:
        fid = json.load(r)['id']
    with du.api('POST', f'https://www.googleapis.com/drive/v3/files/{fid}/permissions?supportsAllDrives=true', tok,
                data=json.dumps(dict(type='anyone', role='reader')).encode(), headers=hdr) as r:
        json.load(r)
    cfg.update(drive_file_id=fid, data_url=data_url(fid))
    CFG.write_text(json.dumps(cfg, indent=1) + '\n')
    return fid


API_JS = '''// Serves the dashboard's data: the public JSON file the pipeline rewrites in Drive (ads_dashboard.py --drive).
module.exports = async (req, res) => {
  try {
    const r = await fetch('__DATA_URL__', { cache: 'no-store' });
    if (!r.ok) throw new Error('drive ' + r.status);
    const text = await r.text();
    JSON.parse(text);
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 's-maxage=300, stale-while-revalidate=86400');
    res.status(200).send(text);
  } catch (e) {
    res.status(502).json({ error: String(e.message || e) });
  }
};
'''


def site_html():
    cfg = json.loads(CFG.read_text()) if CFG.exists() else {}
    if not cfg.get('drive_file_id'):
        sys.exit('no Drive data file yet: run --drive first')
    return TEMPLATE.read_text().replace('__DATA__', '').replace('__DATA_URL__', data_url(cfg['drive_file_id']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', help='one HTML file with the data inside')
    ap.add_argument('--drive', action='store_true', help='rewrite the live data file in Drive')
    ap.add_argument('--site', help='a folder for the Vercel page (index.html, reads the Drive file)')
    ap.add_argument('--no-fetch', action='store_true')
    ap.add_argument('--fb', help="Facebook results JSON from fb_results.py (without it, --drive keeps the live file's)")
    a = ap.parse_args()
    if not (a.out or a.site or a.drive):
        ap.error('--out, --drive or --site')
    res = {}
    if a.out or a.drive:
        rows = ads(not a.no_fetch)
        if not rows:
            sys.exit('no ads found in the tracker')
        today = dt.date.today().isoformat()
        res.update(rows=len(rows), ads=sum(r['c'] for r in rows), batches=len({r['b'] for r in rows}))
        fb = fb_block(json.loads(Path(a.fb).read_text()), rows) if a.fb else (drive_fb() if a.drive else None)
        if fb:
            res.update(fb_matched=len(fb['ads']), fb_other=len(fb['other']), fb_updated=fb['updated'])
        if a.out:
            data = json.dumps(dict(today=today, ads=rows, **({'fb': fb} if fb else {})), separators=(',', ':')).replace('</', '<\\/')
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.out).write_text(TEMPLATE.read_text().replace('__DATA__', data).replace('__DATA_URL__', ''))
            res['out'] = a.out
        if a.drive:
            raw = json.dumps(dict(today=today, ads=compact(rows), **({'fb': fb} if fb else {})), separators=(',', ':')).encode()
            res['drive_file_id'] = push_drive(raw)
    if a.site:
        d = Path(a.site); d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(site_html())
        (d / 'api').mkdir(exist_ok=True)
        (d / 'api' / 'data.js').write_text(API_JS.replace('__DATA_URL__', json.loads(CFG.read_text())['data_url']))
        res['site'] = str(d)
    print(json.dumps(res))


if __name__ == '__main__':
    main()
