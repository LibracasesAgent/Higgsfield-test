#!/usr/bin/env python3
"""The agents' side of the control center (libra-ads.vercel.app/control, source in web/).

The site writes the run queue, the runs and the settings to Vercel Blob (public JSON); the agents never write there.
The agents write one public JSON file in Google Drive, the status file: what each run is doing, its result, and the
Higgsfield balance. The site's GET /api/control merges the two. This script is the only writer of the status file and
re-reads it right before every write.

    python3 pipeline/control_sync.py pending                      queued runs not started yet and not cancelled, with prompts (JSON)
    python3 pipeline/control_sync.py set <id> --status running --session <session id>
    python3 pipeline/control_sync.py set daily-<YYYY-MM-DD> --status running --lane daily --request "Daily batch <date>" --session <id>
    python3 pipeline/control_sync.py set ideas-<YYYY-MM-DD> --status running --lane ideas --product "Hobo 2.0" --session <id>
    python3 pipeline/control_sync.py result <id> --status done|failed|skipped --batch B0xx --link <url> --ads <n> --summary "<text>" --credits <n>
    python3 pipeline/control_sync.py balance <n>                   the Higgsfield balance (the hourly dispatcher)
    python3 pipeline/control_sync.py settings                      the daily winning ads + New ideas settings and caps the site saved (JSON)
    python3 pipeline/control_sync.py due ideas [--date YYYY-MM-DD] is a New ideas run due? {"due", "product" (the next bag in the
                                                                   rotation), "last" (the date of the last ideas run), ...}
    python3 pipeline/control_sync.py status                        the status file as it is now (JSON)
    python3 pipeline/control_sync.py setup [--blob-base URL]       once: creates the public status file in Drive (next to the
                                                                   tracker), writes its id / URL and the Blob base URL into
                                                                   pipeline/data/control.json

Statuses: queued, running, needs_attention, done, failed, skipped (cancelled is the site's: a queued run taken off the queue).
Run ids: r... (queued from the site), daily-<date> and ideas-<date>[-x] (runs the schedules start themselves: they need no
queue entry; give --lane on their first write). `--lane` and `--product` are kept from a run's first write.
New ideas schedule (the same rules as the site, web/api/_lib/lanes.js ideasSchedule): an ideas run is a run with lane "ideas"
that started (running, done, needs_attention); the next is due everyDays after the last one's UTC date; its bag is the one
after the last run's bag in the settings' rotation (the first when none ran yet).
`--local DIR` (tests, the local server in web/dev): the queue is read from DIR/control/... and the status file is DIR/status.json.
Drive login: the same refresh-token login as pipeline/ads_dashboard.py --drive (tracker.token()).
"""
import argparse, json, re, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / 'pipeline' / 'data' / 'control.json'
STATUSES = ('queued', 'running', 'needs_attention', 'done', 'failed', 'skipped')
FINAL = ('done', 'failed', 'skipped')
DEFAULTS = {
    'daily': {'enabled': True, 'winners': 1, 'versions': 8, 'statics': 4},
    'ideas': {'enabled': True, 'everyDays': 3, 'products': ['Hobo Bag', 'Vintage Bag', 'Hobo 2.0', 'Hobo Bag 3-Piece Set'],
              'projects': 2, 'statics': 6},
    'caps': {'daily': 20, 'winners': 30, 'ideas': 120, 'newproduct': 150, 'statics': 40, 'review': 0},
    'weekCeiling': 1000, 'balanceFloor': 100,
    'branch': 'claude/epic-cori-4jcsuw', 'envId': 'env_011WtzGv6wHh6gMshtbvXS4c', 'permMode': 'auto',
}
KEEP_RUNS = 300
EMPTY = lambda: {'_note': 'Made by pipeline/control_sync.py, read by libra-ads.vercel.app/api/control. Do not edit by hand.',
                 'version': 1, 'updatedAt': None, 'balance': None, 'runs': {}}


def now_ms():
    return int(time.time() * 1000)


def load_cfg():
    return json.loads(CFG.read_text()) if CFG.exists() else {}


LANES = ('daily', 'ideas', 'newproduct', 'winners', 'statics', 'review')
COUNTED = ('running', 'done', 'needs_attention')       # what counts as an ideas run for the schedule


def valid_id(i):
    return bool(re.fullmatch(r'r[a-z0-9]{8,16}|(daily|ideas)-\d{4}-\d{2}-\d{2}(-[a-z0-9]{1,12})?', i or ''))


def scheduled_lane(i):
    m = re.match(r'(daily|ideas)-\d{4}-', i or '')
    return m.group(1) if m else None


# ---------------------------------------------------------------- the two places
class Local:
    """A folder: DIR/control/... is what the site wrote, DIR/status.json the status file."""
    def __init__(self, d):
        self.d = Path(d)

    def site(self, path):
        p = self.d / path
        return json.loads(p.read_text()) if p.exists() else None

    def read_status(self):
        p = self.d / 'status.json'
        return json.loads(p.read_text()) if p.exists() else EMPTY()

    def write_status(self, data):
        p = self.d / 'status.json'
        tmp = p.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, indent=1))
        tmp.replace(p)


class Live:
    """Vercel Blob (public URLs, read only) and the Drive status file (Drive API)."""
    def __init__(self, cfg):
        self.cfg = cfg
        self._tok = None

    def token(self):
        if not self._tok:
            sys.path.insert(0, str(ROOT / 'pipeline'))
            import tracker
            self.du, self._tok = tracker.token()
        return self._tok

    def site(self, path):
        base = self.cfg.get('blob_base_url')
        if not base:
            sys.exit('no blob_base_url in pipeline/data/control.json: run `control_sync.py setup --blob-base <url>` first')
        url = f"{base.rstrip('/')}/{path}?t={now_ms()}"
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise

    def fid(self):
        f = self.cfg.get('status_file_id')
        if not f:
            sys.exit('no status file yet: run `python3 pipeline/control_sync.py setup` first')
        return f

    def read_status(self):
        url = f'https://www.googleapis.com/drive/v3/files/{self.fid()}?alt=media&supportsAllDrives=true'
        tok = self.token()
        with self.du.api('GET', url, tok) as r:
            text = r.read().decode('utf-8')
        return json.loads(text) if text.strip() else EMPTY()

    def write_status(self, data):
        url = f'https://www.googleapis.com/upload/drive/v3/files/{self.fid()}?uploadType=media&supportsAllDrives=true'
        with self.du.api('PATCH', url, self.token(), data=json.dumps(data, separators=(',', ':')).encode(),
                         headers={'Content-Type': 'application/json'}) as r:
            json.load(r)


def place(a):
    return Local(a.local) if a.local else Live(load_cfg())


# ---------------------------------------------------------------- changes (each one re-reads, changes, writes)
def change(pl, fn):
    data = pl.read_status()                  # read right before the write
    if not isinstance(data, dict):
        data = EMPTY()
    data.setdefault('runs', {})
    out = fn(data)
    data['updatedAt'] = now_ms()
    runs = data['runs']
    if len(runs) > KEEP_RUNS:                 # keep the newest
        for k in sorted(runs, key=lambda k: runs[k].get('createdAt') or runs[k].get('updatedAt') or 0)[:len(runs) - KEEP_RUNS]:
            del runs[k]
    pl.write_status(data)
    return out


def from_site(pl, rid):
    """What the site stored for a queued run (lane, request, cap, createdAt, product), or {}."""
    if not rid.startswith('r'):
        return {}
    try:
        run = pl.site(f'control/runs/{rid}.json') or {}
    except Exception:
        return {}
    out = {k: run[k] for k in ('lane', 'request', 'cap', 'createdAt') if k in run}
    if (run.get('fields') or {}).get('product'):
        out['product'] = run['fields']['product']
    if run.get('auto'):
        out['auto'] = True
    return out


def check_lane(a):
    if getattr(a, 'lane', None) and a.lane not in LANES:
        sys.exit(f'--lane must be one of {", ".join(LANES)}')


def first_write(r, a, known):
    """A run's first record: what the site knows of it, the schedule's lane for daily-/ideas- ids, --lane, --product."""
    if r:
        return
    r.update(known)
    if a.lane:
        r['lane'] = a.lane
    elif scheduled_lane(a.id):
        r.setdefault('lane', scheduled_lane(a.id))
    if getattr(a, 'product', None):
        r['product'] = a.product
    r.setdefault('createdAt', now_ms())


def cmd_set(a):
    if not valid_id(a.id):
        sys.exit(f'not a run id: {a.id}')
    if a.status not in STATUSES:
        sys.exit(f'--status must be one of {", ".join(STATUSES)}')
    check_lane(a)
    known = from_site(place(a), a.id)
    def fn(data):
        r = data['runs'].setdefault(a.id, {})
        first_write(r, a, known)
        if a.request:
            r['request'] = a.request
        if a.product and not r.get('product'):
            r['product'] = a.product
        if a.cap is not None:
            r['cap'] = a.cap
        r['status'] = a.status
        r['updatedAt'] = now_ms()
        if a.session:
            r['sessionId'] = a.session
        if a.status == 'running' and not r.get('startedAt'):
            r['startedAt'] = now_ms()
        if a.note is not None:
            r['note'] = a.note[:300]
        if a.status in FINAL:
            r.setdefault('finishedAt', now_ms())
        return {a.id: r}
    print(json.dumps(change(place(a), fn)))


def cmd_result(a):
    if not valid_id(a.id):
        sys.exit(f'not a run id: {a.id}')
    if a.link and not a.link.startswith(('https://drive.google.com/', 'https://docs.google.com/')):
        sys.exit('--link must be a Google Drive link')
    if a.ads is not None and a.ads < 0:
        sys.exit('--ads must be 0 or more')
    check_lane(a)
    known = from_site(place(a), a.id)
    def fn(data):
        r = data['runs'].setdefault(a.id, {})
        first_write(r, a, known)
        if a.request:
            r['request'] = a.request
        if a.product and not r.get('product'):
            r['product'] = a.product
        r.update(status=a.status, updatedAt=now_ms(), finishedAt=now_ms())
        r.setdefault('createdAt', r.get('startedAt') or now_ms())
        if a.session:
            r['sessionId'] = a.session
        r['result'] = {'batch': a.batch, 'link': a.link, 'ads': a.ads, 'summary': (a.summary or '')[:500] or None,
                       'credits': a.credits}
        r.pop('note', None)
        return {a.id: r}
    print(json.dumps(change(place(a), fn)))


def cmd_balance(a):
    def fn(data):
        data['balance'] = {'credits': a.credits, 'at': now_ms()}
        return data['balance']
    print(json.dumps(change(place(a), fn)))


def cmd_pending(a):
    pl = place(a)
    queue = pl.site('control/queue.json') or []
    status = pl.read_status().get('runs', {})
    out, cancelled = [], 0
    for q in sorted(queue, key=lambda q: q.get('createdAt') or 0):
        rid = q.get('id')
        if not valid_id(rid) or rid in status:
            continue
        if q.get('cancelled'):
            cancelled += 1
            continue
        run = pl.site(f'control/runs/{rid}.json')
        if not run or not run.get('prompt'):
            print(f'warning: run {rid} is in the queue but its file could not be read', file=sys.stderr)
            continue
        out.append({k: run.get(k) for k in ('id', 'lane', 'title', 'request', 'understood', 'cap', 'createdAt', 'auto',
                                              'branch', 'envId', 'permMode', 'prompt')})
    print(json.dumps({'pending': out, 'count': len(out), 'queued_total': len(queue), 'cancelled': cancelled}, indent=1))


def site_settings(pl):
    s = json.loads(json.dumps(DEFAULTS))
    stored = pl.site('control/settings.json') or {}
    for k, v in stored.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict):
            s[k].update(v)
        else:
            s[k] = v
    return s


def cmd_settings(a):
    print(json.dumps(site_settings(place(a)), indent=1))


def day_of(ms):
    return time.strftime('%Y-%m-%d', time.gmtime(ms / 1000))


def add_days(d, n):
    import datetime as dt
    return (dt.date.fromisoformat(d) + dt.timedelta(days=n)).isoformat()


def ideas_due(runs, ideas, today):
    """The New ideas schedule on `today` (YYYY-MM-DD) from the status file's runs and the ideas settings."""
    products = [p for p in ideas.get('products') or [] if isinstance(p, str)] or DEFAULTS['ideas']['products']
    every = int(ideas.get('everyDays') or 3)
    started = lambda r: r.get('startedAt') or r.get('createdAt') or 0
    done = sorted((r for i, r in runs.items() if isinstance(r, dict) and r.get('status') in COUNTED
                   and (r.get('lane') or scheduled_lane(i)) == 'ideas'), key=started, reverse=True)
    last = day_of(started(done[0])) if done else None
    bag = next((r['product'] for r in done if r.get('product') in products), None)
    product = products[(products.index(bag) + 1) % len(products)] if bag else products[0]
    enabled = bool(ideas.get('enabled', True))
    due = enabled and (last is None or add_days(last, every) <= today)
    return {'due': due, 'product': product, 'last': last, 'enabled': enabled, 'everyDays': every,
            'next': (today if due else add_days(last, every)) if enabled else None,
            'projects': ideas.get('projects'), 'statics': ideas.get('statics')}


def cmd_due(a):
    pl = place(a)
    today = a.date or time.strftime('%Y-%m-%d', time.gmtime())
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', today):
        sys.exit('--date must be YYYY-MM-DD')
    s = site_settings(pl)
    out = ideas_due(pl.read_status().get('runs', {}), s.get('ideas') or {}, today)
    out['cap'] = (s.get('caps') or {}).get('ideas')
    print(json.dumps(out, indent=1))


def cmd_status(a):
    print(json.dumps(place(a).read_status(), indent=1))


def cmd_setup(a):
    cfg = load_cfg()
    cfg.setdefault('_help', CFG_HELP)
    if a.blob_base:
        if not a.blob_base.startswith('https://') or 'blob.vercel-storage.com' not in a.blob_base:
            sys.exit('--blob-base must look like https://<store>.public.blob.vercel-storage.com')
        cfg['blob_base_url'] = a.blob_base.rstrip('/')
    if not cfg.get('status_file_id'):
        sys.path.insert(0, str(ROOT / 'pipeline'))
        import tracker as t
        du, tok = t.token()
        meta = json.dumps(dict(name='Control center status (made by the pipeline, do not edit).json', mimeType='application/json',
                               parents=[t.load_cfg()['folder']])).encode()
        raw = json.dumps(dict(EMPTY(), updatedAt=now_ms())).encode()
        boundary = 'libraCtl5e1b'
        body = (f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'.encode() + meta +
                f'\r\n--{boundary}\r\nContent-Type: application/json\r\n\r\n'.encode() + raw + f'\r\n--{boundary}--'.encode())
        with du.api('POST', 'https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true&fields=id',
                    tok, data=body, headers={'Content-Type': f'multipart/related; boundary={boundary}'}) as r:
            fid = json.load(r)['id']
        with du.api('POST', f'https://www.googleapis.com/drive/v3/files/{fid}/permissions?supportsAllDrives=true', tok,
                    data=json.dumps(dict(type='anyone', role='reader')).encode(), headers={'Content-Type': 'application/json'}) as r:
            json.load(r)
        cfg.update(status_file_id=fid, status_url=f'https://drive.usercontent.google.com/download?id={fid}&export=download')
    CFG.write_text(json.dumps(cfg, indent=1) + '\n')
    print(json.dumps({'status_file_id': cfg.get('status_file_id'), 'CONTROL_STATUS_URL (Vercel env)': cfg.get('status_url'),
                      'blob_base_url': cfg.get('blob_base_url')}, indent=1))


CFG_HELP = ('The control center (web/, libra-ads.vercel.app/control): status_url is the public Drive status file that '
            'pipeline/control_sync.py writes and the site reads (Vercel env CONTROL_STATUS_URL); blob_base_url is the public '
            'Vercel Blob store the site writes the queue, runs and settings to. `control_sync.py setup` fills both.')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--local', help='a folder instead of Blob + Drive (tests, web/dev/server.mjs)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('pending')
    p = sub.add_parser('set')
    p.add_argument('id'); p.add_argument('--status', required=True); p.add_argument('--session')
    p.add_argument('--lane', help='kept from the first write'); p.add_argument('--product', help='the bag (kept from the first write)')
    p.add_argument('--request'); p.add_argument('--cap', type=float); p.add_argument('--note')
    p = sub.add_parser('result')
    p.add_argument('id'); p.add_argument('--status', required=True, choices=FINAL)
    p.add_argument('--batch'); p.add_argument('--link'); p.add_argument('--summary'); p.add_argument('--credits', type=float)
    p.add_argument('--ads', type=int, help='how many ad files the run delivered'); p.add_argument('--session')
    p.add_argument('--lane', help='for a run with no record yet'); p.add_argument('--product'); p.add_argument('--request')
    p = sub.add_parser('balance'); p.add_argument('credits', type=float)
    sub.add_parser('settings'); sub.add_parser('status')
    p = sub.add_parser('due', help='is a scheduled run due?'); p.add_argument('what', choices=['ideas']); p.add_argument('--date')
    p = sub.add_parser('setup'); p.add_argument('--blob-base')
    a = ap.parse_args(argv)
    if a.cmd == 'setup' and a.local:
        sys.exit('setup works on Drive only')
    {'pending': cmd_pending, 'set': cmd_set, 'result': cmd_result, 'balance': cmd_balance, 'settings': cmd_settings,
     'status': cmd_status, 'setup': cmd_setup, 'due': cmd_due}[a.cmd](a)


if __name__ == '__main__':
    main()
