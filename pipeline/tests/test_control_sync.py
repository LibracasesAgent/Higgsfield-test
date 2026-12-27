#!/usr/bin/env python3
"""pipeline/control_sync.py against a local folder (--local): pending, set, result, balance, settings, due ideas, the rules."""
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CS = ROOT / 'pipeline' / 'control_sync.py'
MS = 86400000


def run(d, *args, ok=True):
    p = subprocess.run([sys.executable, str(CS), '--local', str(d), *args], capture_output=True, text=True)
    if ok and p.returncode:
        raise AssertionError(f'{args}: {p.stderr}')
    return (json.loads(p.stdout) if p.stdout.strip() else None) if ok else p


def status(d):
    return json.loads((d / 'status.json').read_text())


def put_status(d, s):
    (d / 'status.json').write_text(json.dumps(s))


def main():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        (d / 'control' / 'runs').mkdir(parents=True)
        q = [{'id': 'raaaaaaaa1', 'lane': 'winners', 'createdAt': 1, 'cancelled': False, 'request': 'a', 'cap': 30},
             {'id': 'raaaaaaaa2', 'lane': 'ideas', 'createdAt': 2, 'cancelled': True, 'request': 'b', 'cap': 120},
             {'id': 'raaaaaaaa3', 'lane': 'statics', 'createdAt': 3, 'cancelled': False, 'request': 'c', 'cap': 40}]
        (d / 'control' / 'queue.json').write_text(json.dumps(q))
        for x in q:
            (d / 'control' / 'runs' / f"{x['id']}.json").write_text(json.dumps(dict(x, prompt='Dashboard run ... ' + x['id'], title='t',
                                                                              branch='b', envId='env_x', permMode='auto',
                                                                              fields={'product': 'Hobo 2.0'})))
        p = run(d, 'pending')
        assert [x['id'] for x in p['pending']] == ['raaaaaaaa1', 'raaaaaaaa3'], p
        assert p['cancelled'] == 1 and p['pending'][0]['prompt'].endswith('raaaaaaaa1')
        run(d, 'set', 'raaaaaaaa1', '--status', 'running', '--session', 'session_01abc')
        assert [x['id'] for x in run(d, 'pending')['pending']] == ['raaaaaaaa3']
        st = run(d, 'status')['runs']['raaaaaaaa1']
        assert st['status'] == 'running' and st['sessionId'] == 'session_01abc' and st['lane'] == 'winners' and st['startedAt']
        assert st['product'] == 'Hobo 2.0', 'the bag comes from the site run file'
        run(d, 'result', 'raaaaaaaa1', '--status', 'done', '--batch', 'B071', '--link', 'https://drive.google.com/drive/folders/x',
            '--ads', '8', '--summary', 'Made 8 versions.', '--credits', '2.5')
        st = run(d, 'status')['runs']['raaaaaaaa1']
        assert st['result'] == {'batch': 'B071', 'link': 'https://drive.google.com/drive/folders/x', 'ads': 8, 'summary': 'Made 8 versions.', 'credits': 2.5}
        assert st['status'] == 'done' and st['finishedAt'] and st['sessionId'] == 'session_01abc'

        # runs the schedules start themselves: no queue entry, the lane from the id or --lane on the first write
        run(d, 'set', 'daily-2026-12-23', '--status', 'running', '--request', 'Daily batch 2026-12-23', '--session', 'session_02')
        assert run(d, 'status')['runs']['daily-2026-12-23']['lane'] == 'daily'
        run(d, 'result', 'ideas-2026-12-20', '--status', 'done', '--lane', 'ideas', '--product', 'Hobo Bag', '--ads', '14',
            '--link', 'https://drive.google.com/drive/folders/i')
        r = run(d, 'status')['runs']['ideas-2026-12-20']
        assert r['lane'] == 'ideas' and r['product'] == 'Hobo Bag' and r['result']['ads'] == 14
        run(d, 'set', 'ideas-2026-12-20', '--status', 'done', '--lane', 'winners', '--product', 'Vintage Bag')
        r = run(d, 'status')['runs']['ideas-2026-12-20']
        assert r['lane'] == 'ideas' and r['product'] == 'Hobo Bag', 'lane and bag are kept from the first write'
        run(d, 'result', 'rbbbbbbbb1', '--status', 'skipped', '--lane', 'review')
        assert run(d, 'status')['runs']['rbbbbbbbb1']['lane'] == 'review'

        # refusals
        assert run(d, 'set', '../x', '--status', 'running', ok=False).returncode
        assert run(d, 'set', 'raaaaaaaa3', '--status', 'bogus', ok=False).returncode
        assert run(d, 'set', 'raaaaaaaa3', '--status', 'running', '--lane', 'nope', ok=False).returncode
        assert run(d, 'result', 'raaaaaaaa3', '--status', 'done', '--link', 'https://evil.example/x', ok=False).returncode
        assert run(d, 'result', 'raaaaaaaa3', '--status', 'done', '--ads', '-1', ok=False).returncode
        assert run(d, 'due', 'ideas', '--date', 'tuesday', ok=False).returncode

        # balance and settings (daily + ideas)
        assert run(d, 'balance', '987.5')['credits'] == 987.5
        s = run(d, 'settings')
        assert s['daily'] == {'enabled': True, 'winners': 1, 'versions': 8, 'statics': 4}
        assert s['ideas'] == {'enabled': True, 'everyDays': 3, 'products': ['Hobo Bag', 'Vintage Bag', 'Hobo 2.0', 'Hobo Bag 3-Piece Set'],
                              'projects': 2, 'statics': 6}
        assert s['caps']['ideas'] == 120
        (d / 'control' / 'settings.json').write_text(json.dumps({'daily': {'enabled': False, 'versions': 10}, 'caps': {'daily': 25},
                                                                  'ideas': {'everyDays': 2, 'products': ['Vintage Bag', 'Hobo Bag']}}))
        s = run(d, 'settings')
        assert s['daily'] == {'enabled': False, 'winners': 1, 'versions': 10, 'statics': 4} and s['caps']['daily'] == 25 and s['caps']['ideas'] == 120
        assert s['ideas']['everyDays'] == 2 and s['ideas']['products'] == ['Vintage Bag', 'Hobo Bag'] and s['ideas']['projects'] == 2

        # due ideas: the last ideas run was Hobo Bag on 2026-12-20 (UTC); every 2 days; rotation [Vintage Bag, Hobo Bag]
        st = status(d); st['runs']['ideas-2026-12-20']['startedAt'] = 1797724800000 + 3600000   # 2026-12-20 01:00 UTC
        put_status(d, st)
        due = run(d, 'due', 'ideas', '--date', '2026-12-21')
        assert due['due'] is False and due['last'] == '2026-12-20' and due['product'] == 'Vintage Bag' and due['next'] == '2026-12-22', due
        assert run(d, 'due', 'ideas', '--date', '2026-12-22')['due'] is True
        # a failed or skipped ideas run does not move the clock; a running one does
        st = status(d)
        st['runs']['ideas-2026-12-22'] = {'lane': 'ideas', 'status': 'failed', 'product': 'Vintage Bag', 'startedAt': 1797724800000 + 2 * MS}
        st['runs']['raaaaaaaa9'] = {'lane': 'ideas', 'status': 'skipped', 'startedAt': 1797724800000 + 2 * MS}
        put_status(d, st)
        assert run(d, 'due', 'ideas', '--date', '2026-12-22')['due'] is True
        st['runs']['ideas-2026-12-22']['status'] = 'running'; put_status(d, st)
        due = run(d, 'due', 'ideas', '--date', '2026-12-22')
        assert due['due'] is False and due['last'] == '2026-12-22' and due['product'] == 'Hobo Bag', 'Vintage Bag ran: Hobo Bag is next (wraps)'
        # off: never due
        (d / 'control' / 'settings.json').write_text(json.dumps({'ideas': {'enabled': False}}))
        due = run(d, 'due', 'ideas', '--date', '2027-01-30')
        assert due['due'] is False and due['next'] is None and due['enabled'] is False
        # nothing ran yet: due now, the first bag
        e = Path(t) / 'empty'; e.mkdir()
        due = run(e, 'due', 'ideas', '--date', '2026-12-27')
        assert due == dict(due, due=True, product='Hobo Bag', last=None, next='2026-12-27'), due
    print('control_sync: all checks passed')


if __name__ == '__main__':
    main()
