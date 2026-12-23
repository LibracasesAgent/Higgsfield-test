#!/usr/bin/env python3
"""pipeline/control_sync.py against a local folder (--local): pending, set, result, balance, settings, the status rules."""
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CS = ROOT / 'pipeline' / 'control_sync.py'


def run(d, *args, ok=True):
    p = subprocess.run([sys.executable, str(CS), '--local', str(d), *args], capture_output=True, text=True)
    if ok and p.returncode:
        raise AssertionError(f'{args}: {p.stderr}')
    return (json.loads(p.stdout) if p.stdout.strip() else None) if ok else p


def main():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        (d / 'control' / 'runs').mkdir(parents=True)
        q = [{'id': 'raaaaaaaa1', 'lane': 'winners', 'createdAt': 1, 'cancelled': False, 'request': 'a', 'cap': 30},
             {'id': 'raaaaaaaa2', 'lane': 'ideas', 'createdAt': 2, 'cancelled': True, 'request': 'b', 'cap': 250},
             {'id': 'raaaaaaaa3', 'lane': 'statics', 'createdAt': 3, 'cancelled': False, 'request': 'c', 'cap': 40}]
        (d / 'control' / 'queue.json').write_text(json.dumps(q))
        for x in q:
            (d / 'control' / 'runs' / f"{x['id']}.json").write_text(json.dumps(dict(x, prompt='Dashboard run ... ' + x['id'], title='t',
                                                                              branch='b', envId='env_x', permMode='auto')))
        p = run(d, 'pending')
        assert [x['id'] for x in p['pending']] == ['raaaaaaaa1', 'raaaaaaaa3'], p
        assert p['cancelled'] == 1 and p['pending'][0]['prompt'].endswith('raaaaaaaa1')
        run(d, 'set', 'raaaaaaaa1', '--status', 'running', '--session', 'session_01abc')
        assert [x['id'] for x in run(d, 'pending')['pending']] == ['raaaaaaaa3']
        st = run(d, 'status')['runs']['raaaaaaaa1']
        assert st['status'] == 'running' and st['sessionId'] == 'session_01abc' and st['lane'] == 'winners' and st['startedAt']
        run(d, 'result', 'raaaaaaaa1', '--status', 'done', '--batch', 'B071', '--link', 'https://drive.google.com/drive/folders/x',
            '--summary', 'Made 8 versions.', '--credits', '2.5')
        st = run(d, 'status')['runs']['raaaaaaaa1']
        assert st['result'] == {'batch': 'B071', 'link': 'https://drive.google.com/drive/folders/x', 'summary': 'Made 8 versions.', 'credits': 2.5}
        assert st['status'] == 'done' and st['finishedAt'] and st['sessionId'] == 'session_01abc'
        # a scheduled daily run records itself
        run(d, 'set', 'daily-2026-12-23', '--status', 'running', '--request', 'Daily batch 2026-12-23', '--session', 'session_02')
        assert run(d, 'status')['runs']['daily-2026-12-23']['lane'] == 'daily'
        # refusals
        assert run(d, 'set', '../x', '--status', 'running', ok=False).returncode
        assert run(d, 'set', 'raaaaaaaa3', '--status', 'bogus', ok=False).returncode
        assert run(d, 'result', 'raaaaaaaa3', '--status', 'done', '--link', 'https://evil.example/x', ok=False).returncode
        # balance and settings
        assert run(d, 'balance', '987.5')['credits'] == 987.5
        assert run(d, 'settings')['daily'] == {'enabled': True, 'winners': 1, 'versions': 8, 'statics': 4}
        (d / 'control' / 'settings.json').write_text(json.dumps({'daily': {'enabled': False, 'versions': 10}, 'caps': {'daily': 25}}))
        s = run(d, 'settings')
        assert s['daily'] == {'enabled': False, 'winners': 1, 'versions': 10, 'statics': 4} and s['caps']['daily'] == 25 and s['caps']['ideas'] == 250
    print('control_sync: all checks passed')


if __name__ == '__main__':
    main()
