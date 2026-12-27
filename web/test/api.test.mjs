// The site end to end on the local server: the login and its roles, the pages, the APIs, the queue files the dispatcher
// reads, and a run's whole life through pipeline/control_sync.py --local (pending -> running -> result) back on the page.
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, rm, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { start, DEV_LOGINS } from '../dev/server.mjs';
import { hmac } from '../api/_lib/auth.js';

const REPO = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const sync = (dir, ...args) => JSON.parse(execFileSync('python3', [join(REPO, 'pipeline', 'control_sync.py'), '--local', dir, ...args], { encoding: 'utf8' }));

async function login(base, [user, pass], next) {
  const body = new URLSearchParams({ user, pass, ...(next ? { next } : {}) });
  const r = await fetch(base + '/login', { method: 'POST', body, redirect: 'manual' });
  const c = r.headers.get('set-cookie');
  return { status: r.status, location: r.headers.get('location'), cookie: c ? c.split(';')[0] : null };
}
const get = (base, path, cookie) => fetch(base + path, { headers: cookie ? { cookie } : {}, redirect: 'manual' });
const post = (base, path, cookie, body, extra = {}) => fetch(base + path, { method: 'POST', redirect: 'manual', headers: { 'content-type': 'application/json', origin: base, ...(cookie ? { cookie } : {}), ...extra }, body: JSON.stringify(body) });

test('with a team login: roles, queue, cancel, settings, and a run recorded by control_sync.py', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'lc-api-'));
  const s = await start({ dir });
  try {
    const B = s.base;
    // signed out
    let r = await get(B, '/');
    assert.equal(r.status, 303); assert.equal(r.headers.get('location'), '/login');
    r = await get(B, '/control');
    assert.equal(r.headers.get('location'), '/login?next=%2Fcontrol');
    r = await get(B, '/api/control');
    assert.equal(r.status, 401);
    r = await get(B, '/login');
    assert.equal(r.status, 200); assert.match(await r.text(), /Sign in/);

    // logins
    const bad = await login(B, ['team', 'nope']);
    assert.equal(bad.status, 401); assert.equal(bad.cookie, null);
    const cl = await login(B, DEV_LOGINS.client, '/control');
    assert.equal(cl.location, '/control', 'back to the page asked for');
    const ad = await login(B, DEV_LOGINS.admin);
    assert.equal(ad.location, '/');
    assert.match(cl.cookie, /^lc_dash=\d+\.client\.[0-9a-f]{64}$/);
    assert.match(ad.cookie, /^lc_dash=\d+\.admin\.[0-9a-f]{64}$/);
    assert.equal((await login(B, ['team', 'team-pass'], '//evil.example')).location, '/', 'no redirect off the site');

    // pages
    r = await get(B, '/', cl.cookie);
    const results = await r.text();
    assert.equal(r.status, 200);
    assert.ok(results.includes('<a href="/" aria-current="page">') && results.includes('href="/control"') && results.includes('href="/logout"'));
    r = await get(B, '/control', cl.cookie);
    assert.equal(r.status, 200); const page = await r.text();
    for (const h of ['Daily winning ads', 'New ideas', 'New products', 'Runs']) assert.ok(page.includes(`<h2>${h}</h2>`), h);
    assert.equal((await get(B, '/control.html', cl.cookie)).headers.get('location'), '/control', 'clean URLs');

    // client: sees, can't start
    let c = await (await get(B, '/api/control', cl.cookie)).json();
    assert.deepEqual(c.me, { role: 'client', canRequest: false });
    assert.equal(c.requests.on, true);
    assert.equal(c.settings.envId, undefined, 'dispatcher details are for the team only');
    assert.equal(c.storage, undefined);
    assert.equal((await post(B, '/api/runs', cl.cookie, { lane: 'winners' })).status, 403);
    assert.equal((await post(B, '/api/settings', cl.cookie, { daily: { enabled: false } })).status, 403);

    // an old role-less cookie (what the live site hands out today) is a client
    const exp = String(Math.floor(Date.now() / 1000) + 3600);
    const old = `lc_dash=${exp}.${await hmac(process.env.DASH_SECRET, exp)}`;
    assert.equal((await (await get(B, '/api/control', old)).json()).me.role, 'client');

    // admin
    c = await (await get(B, '/api/control', ad.cookie)).json();
    assert.deepEqual(c.me, { role: 'admin', canRequest: true });
    assert.equal(c.storage.kind, 'file');
    assert.equal((await post(B, '/api/runs', ad.cookie, { lane: 'winners' }, { origin: 'https://evil.example' })).status, 403, 'cross-site');
    assert.equal((await post(B, '/api/runs', ad.cookie, { lane: 'nope' })).status, 400);
    assert.equal((await post(B, '/api/runs', ad.cookie, { lane: 'ideas', request: '' })).status, 400, 'new ideas need words');

    r = await post(B, '/api/runs', ad.cookie, { lane: 'winners', request: '8 versions of 290-H5, the daughter one', fields: { winner: '290-H5', versions: 8 } });
    assert.equal(r.status, 201);
    const w = await r.json();
    assert.match(w.id, /^r[a-z0-9]+$/);
    assert.ok(w.prompt.includes(`Dashboard run id: ${w.id}.`) && w.prompt.includes('Winner(s): 290-H5. Versions per winner: 8.'));
    const q2 = await (await post(B, '/api/runs', ad.cookie, { lane: 'ideas', request: 'New Year batch', fields: { product: 'Vintage Bag', statics: 8, videos: 3 } })).json();

    // what the dispatcher reads
    const queue = JSON.parse(await readFile(join(dir, 'control/queue.json'), 'utf8'));
    assert.deepEqual(queue.map(x => [x.id, x.lane, x.cancelled]), [[w.id, 'winners', false], [q2.id, 'ideas', false]]);
    const runFile = JSON.parse(await readFile(join(dir, `control/runs/${w.id}.json`), 'utf8'));
    assert.equal(runFile.prompt, w.prompt);
    assert.equal(runFile.cap, 30); assert.equal(runFile.branch, 'claude/epic-cori-4jcsuw'); assert.equal(runFile.permMode, 'auto');

    // cancel the second; it no longer shows as pending
    assert.equal((await post(B, `/api/runs/${q2.id}/cancel`, cl.cookie, {})).status, 403);
    assert.equal((await post(B, '/api/runs/rzzzzzzzzzz/cancel', ad.cookie, {})).status, 404);
    assert.equal((await post(B, `/api/runs/${q2.id}/cancel`, ad.cookie, {})).status, 200);

    // the agents' side
    let p = sync(dir, 'pending');
    assert.deepEqual(p.pending.map(x => x.id), [w.id]);
    assert.equal(p.cancelled, 1);
    assert.equal(p.pending[0].prompt, w.prompt);
    sync(dir, 'set', w.id, '--status', 'running', '--session', 'session_01ABCdef');
    assert.equal(sync(dir, 'pending').count, 0, 'a started run is not pending any more');
    assert.equal((await post(B, `/api/runs/${w.id}/cancel`, ad.cookie, {})).status, 409, 'too late to cancel');
    sync(dir, 'balance', '1234.5');
    sync(dir, 'result', w.id, '--status', 'done', '--batch', 'B071', '--link', 'https://drive.google.com/drive/folders/xyz', '--summary', '8 versions of 290-H5.', '--credits', '3');
    sync(dir, 'set', 'daily-2026-12-22', '--status', 'running', '--request', 'Daily batch 2026-12-22');
    sync(dir, 'result', 'daily-2026-12-22', '--status', 'skipped', '--summary', 'Daily batches were off.');

    c = await (await get(B, '/api/control', cl.cookie)).json();
    const byId = Object.fromEntries(c.runs.map(x => [x.id, x]));
    assert.equal(byId[w.id].status, 'done');
    assert.equal(byId[w.id].sessionId, 'session_01ABCdef');
    assert.deepEqual(byId[w.id].result, { batch: 'B071', link: 'https://drive.google.com/drive/folders/xyz', summary: '8 versions of 290-H5.', ads: null }, 'the client: no credits');
    assert.equal(byId[q2.id].status, 'cancelled');
    assert.equal(byId['daily-2026-12-22'].lane, 'daily');
    assert.equal(byId['daily-2026-12-22'].status, 'skipped');
    assert.equal(c.balance, undefined, 'the client: no balance');
    const ac = await (await get(B, '/api/control', ad.cookie)).json();
    assert.equal(ac.balance.credits, 1234.5);
    assert.equal(ac.runs.find(x => x.id === w.id).result.credits, 3, 'the team sees credits');
    assert.ok(!JSON.stringify(c).includes('Hard limits for this run') && !JSON.stringify(ac).includes('Hard limits for this run'), 'no prompts in /api/control');

    // settings
    r = await post(B, '/api/settings', ad.cookie, { daily: { enabled: false, versions: 10 }, caps: { daily: 25 } });
    assert.equal(r.status, 200);
    const set = sync(dir, 'settings');
    assert.equal(set.daily.enabled, false); assert.equal(set.daily.versions, 10); assert.equal(set.caps.daily, 25); assert.equal(set.daily.winners, 1);

    // guards: the balance floor blocks, the weekly ceiling asks
    sync(dir, 'balance', '120');
    r = await post(B, '/api/runs', ad.cookie, { lane: 'statics', request: '8 statics', fields: { statics: 8 } });
    assert.equal(r.status, 409); assert.equal((await r.json()).block, 'balance');
    sync(dir, 'balance', '5000');
    await post(B, '/api/settings', ad.cookie, { weekCeiling: 30 });   // 3 used + a 40 cap > 30
    r = await post(B, '/api/runs', ad.cookie, { lane: 'statics', request: '8 statics', fields: { statics: 8 } });
    const wk = await r.json();
    assert.equal(r.status, 409); assert.equal(wk.canOverride, true);
    r = await post(B, '/api/runs', ad.cookie, { lane: 'statics', request: '8 statics', fields: { statics: 8 }, override: true });
    assert.equal(r.status, 201);

    // sign out
    r = await get(B, '/logout', ad.cookie);
    assert.equal(r.headers.get('location'), '/login'); assert.match(r.headers.get('set-cookie'), /Max-Age=0/);
  } finally { await s.close(); await rm(dir, { recursive: true, force: true }); }
});

test('without a team login: no admin, requests off, everything still shows', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'lc-api-'));
  const s = await start({ dir, admin: false });
  try {
    const team = await login(s.base, DEV_LOGINS.admin);
    assert.equal(team.status, 401, 'the team login does not exist');
    const cl = await login(s.base, DEV_LOGINS.client);
    const c = await (await get(s.base, '/api/control', cl.cookie)).json();
    assert.deepEqual(c.requests, { on: false, why: 'no-admin' });
    assert.equal(c.me.canRequest, false);
    assert.equal((await post(s.base, '/api/runs', cl.cookie, { lane: 'winners' })).status, 403);
  } finally { await s.close(); await rm(dir, { recursive: true, force: true }); }
});


// Every key name the client must never get, at any depth of /api/control.
const MONEY = ['credits', 'balance', 'cap', 'caps', 'reserved', 'ceiling', 'weekCeiling', 'balanceFloor', 'storage', 'branch', 'envId', 'permMode'];
function keysDeep(o, out = new Set()) {
  if (Array.isArray(o)) o.forEach(x => keysDeep(x, out));
  else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { out.add(k); keysDeep(v, out); }
  return out;
}

test('three pipelines: scheduled runs from control_sync.py, the New ideas schedule, the automatic ideas run, no credits for the client', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'lc-api-'));
  const s = await start({ dir });
  try {
    const B = s.base;
    const cl = (await login(B, DEV_LOGINS.client)).cookie, ad = (await login(B, DEV_LOGINS.admin)).cookie;
    const today = new Date().toISOString().slice(0, 10), back = n => new Date(Date.now() - n * 864e5).toISOString().slice(0, 10);

    // honest empty state: nothing written yet
    let c = await (await get(B, '/api/control', cl)).json();
    assert.deepEqual(c.runs, []);
    assert.deepEqual(c.delivered, { runs: 0, batches: 0, ads: null });
    assert.equal(c.ideas.due, true); assert.equal(c.ideas.product, 'Hobo Bag'); assert.equal(c.ideas.last, null);
    let a = await (await get(B, '/api/control', ad)).json();
    assert.equal(a.balance, null, 'no balance until the dispatcher records one');

    // the schedules' own runs: no queue entry, written by control_sync.py only
    sync(dir, 'set', 'daily-' + back(1), '--status', 'running', '--lane', 'daily', '--session', 'session_01D');
    sync(dir, 'result', 'daily-' + back(1), '--status', 'done', '--batch', 'B080', '--link', 'https://drive.google.com/drive/folders/d', '--ads', '12', '--credits', '1');
    sync(dir, 'set', 'ideas-' + back(1), '--status', 'running', '--lane', 'ideas', '--product', 'Vintage Bag', '--session', 'session_01I');
    sync(dir, 'result', 'ideas-' + back(1), '--status', 'done', '--batch', 'B081', '--link', 'https://drive.google.com/drive/folders/i', '--ads', '14', '--credits', '60');
    sync(dir, 'balance', '900');
    c = await (await get(B, '/api/control', cl)).json();
    const ids = c.runs.map(r => [r.id, r.lane, r.scheduled, r.status]);
    assert.deepEqual(ids.sort(), [['daily-' + back(1), 'daily', true, 'done'], ['ideas-' + back(1), 'ideas', true, 'done']].sort());
    assert.equal(c.runs.find(r => r.lane === 'ideas').product, 'Vintage Bag');
    assert.deepEqual(c.delivered, { runs: 2, batches: 2, ads: 26 });
    // the schedule: last run yesterday, every 3 days, the bag after the Vintage Bag; the same answer as control_sync.py due ideas
    const due = sync(dir, 'due', 'ideas', '--date', today);
    assert.deepEqual({ due: c.ideas.due, product: c.ideas.product, last: c.ideas.last }, { due: due.due, product: due.product, last: due.last });
    assert.deepEqual([c.ideas.due, c.ideas.product, c.ideas.last], [false, 'Hobo 2.0', today], 'it started today (its start time counts, not its name)');

    // no credits or limits for the client, anywhere in the answer
    const leak = [...keysDeep(c)].filter(k => MONEY.includes(k));
    assert.deepEqual(leak, [], 'client /api/control has no ' + leak.join(', '));
    assert.equal(c.week, undefined, 'no 7-day reserve');
    assert.deepEqual(Object.keys(c.settings).sort(), ['daily', 'ideas']);
    a = await (await get(B, '/api/control', ad)).json();
    assert.ok(a.balance && a.week && a.settings.caps && a.runs.every(r => 'cap' in r), 'the team login sees them');

    // ideas schedule settings: saved, clamped, read by the agents
    let r = await post(B, '/api/settings', ad, { ideas: { enabled: true, everyDays: 2, products: ['Hobo 2.0', 'Vintage Bag', 'Not a bag'], projects: 1, statics: 20 }, caps: { ideas: 80 } });
    assert.equal(r.status, 200);
    const set = sync(dir, 'settings');
    assert.deepEqual(set.ideas, { enabled: true, everyDays: 2, products: ['Hobo 2.0', 'Vintage Bag'], projects: 1, statics: 12 });
    assert.equal(set.caps.ideas, 80);
    assert.equal((await post(B, '/api/settings', cl, { ideas: { enabled: false } })).status, 403);
    c = await (await get(B, '/api/control', cl)).json();
    assert.deepEqual([c.ideas.everyDays, c.ideas.product], [2, 'Hobo 2.0'], 'Vintage Bag ran last; in [Hobo 2.0, Vintage Bag] the next is Hobo 2.0');

    // "Run one now" on the New ideas schedule: the bag in turn, the schedule's numbers, the research prompt
    r = await post(B, '/api/runs', ad, { lane: 'ideas', auto: true });
    assert.equal(r.status, 201);
    const auto = await r.json();
    assert.deepEqual(auto.run.fields, { product: 'Hobo 2.0', videos: 1, statics: 12 });
    assert.equal(auto.run.cap, 80); assert.equal(auto.run.auto, true);
    assert.ok(auto.prompt.includes('Pipeline: NEW IDEAS, the automatic run (every 2 days') && auto.prompt.includes('Bag: Hobo 2.0.'));
    const pend = sync(dir, 'pending');
    assert.equal(pend.pending[0].id, auto.id); assert.equal(pend.pending[0].auto, true);
    sync(dir, 'set', auto.id, '--status', 'running', '--session', 'session_01A');
    const st = JSON.parse(await readFile(join(dir, 'status.json'), 'utf8')).runs[auto.id];
    assert.deepEqual([st.lane, st.product, st.auto], ['ideas', 'Hobo 2.0', true], 'the bag and lane come from the site run file');
    c = await (await get(B, '/api/control', cl)).json();
    const row = c.runs.find(x => x.id === auto.id);
    assert.deepEqual([row.lane, row.auto, row.product, row.status], ['ideas', true, 'Hobo 2.0', 'running']);
    assert.deepEqual([c.ideas.last, c.ideas.product, c.ideas.due], [today, 'Vintage Bag', false], 'the run started today moves the clock and the rotation');
    assert.deepEqual(sync(dir, 'due', 'ideas', '--date', today).product, 'Vintage Bag');
  } finally { await s.close(); await rm(dir, { recursive: true, force: true }); }
});
