// The prompt each queued run gets, the request fields and the settings rules.
import test from 'node:test';
import assert from 'node:assert/strict';
import { buildPrompt, fieldsOf, settingsOf, mergeSettings, capOf, LANES, mergeRuns, reservedThisWeek, nextDaily, validRunId, newRunId, runTitle } from '../api/_lib/lanes.js';

const NOW = Date.UTC(2026, 11, 23, 10, 0);

test('every pipeline prompt names the run id, the runbook, the cap and how to record the result', () => {
  for (const l of LANES) {
    const id = 'rabc12345xyz';
    const p = buildPrompt({ id, lane: l.id, request: 'hello', fields: {}, settings: null, now: NOW });
    assert.match(p, /^Dashboard run: /, l.id);
    assert.ok(p.includes(`Dashboard run id: ${id}.`), l.id);
    assert.ok(p.includes('docs/RUNBOOKS.md'), l.id);
    assert.ok(p.includes(`python3 pipeline/control_sync.py result ${id} --status done|failed|skipped`), l.id);
    assert.ok(p.includes('Never publish anywhere. Never delete or move Drive files.'), l.id);
    assert.ok(p.includes('2026-12-23'), l.id);
    const cap = capOf(settingsOf(null), l.id);
    assert.ok(l.id === 'review' ? p.includes('0 credits: no Higgsfield generation at all.') : p.includes(`Credit cap: ${cap} credits`), l.id);
  }
});

test('winners: the fields become the winner and the versions', () => {
  const p = buildPrompt({ id: 'rabc12345xyz', lane: 'winners', request: '8 versions of 290-H5, the daughter one', fields: fieldsOf('winners', { winner: '290-H5', versions: '8' }) });
  assert.ok(p.includes('Pipeline: WINNING AD -> VERSIONS. Follow docs/RUNBOOKS.md section "Winner versions" step by step.'));
  assert.ok(p.includes('Winner(s): 290-H5. Versions per winner: 8.'));
  assert.ok(p.includes('Understood as: winner 290-H5; 8 versions.'));
  const none = buildPrompt({ id: 'rabc12345xyz', lane: 'winners', request: '', fields: {} });
  assert.ok(none.includes("Winner(s): none named: the account's top winning video of the last 7 days"));
});

test('new ideas: counts not named are 0, none named = defaults; the theme and product are passed on', () => {
  const p = buildPrompt({ id: 'rabc12345xyz', lane: 'ideas', request: 'New Year batch', fields: fieldsOf('ideas', { product: 'Vintage Bag', theme: 'New Year', videos: 3 }), settings: { caps: { ideas: 120 } } });
  assert.ok(p.includes('Understood as: product Vintage Bag; theme "New Year"; 0 statics; 3 video projects (4 hook versions each).'));
  assert.ok(p.includes('The whole batch is capped at 120 credits.'));
  const d = buildPrompt({ id: 'rabc12345xyz', lane: 'ideas', request: 'x', fields: {} });
  assert.ok(d.includes("no numbers given: the pipeline's defaults"));
});

test('daily (queued by hand) carries the daily settings; statics only keeps its hard limits', () => {
  const p = buildPrompt({ id: 'rabc12345xyz', lane: 'daily', settings: { daily: { winners: 2, versions: 10, statics: 0 } } });
  assert.ok(p.includes('Pipeline: DAILY BATCH (daily winning ads). Follow docs/RUNBOOKS.md section "Daily batch" step by step.'));
  assert.ok(p.includes('winning videos 2, versions per winner 10, poster statics 0'));
  assert.ok(p.includes('(the daily winning ads batch, queued by hand from the control center)'));
  const s = buildPrompt({ id: 'rabc12345xyz', lane: 'statics', request: '8 Christmas statics', fields: { statics: 8 } });
  assert.ok(s.includes('plan with --statics N --projects 0') && s.includes('no motion still'));
  const n = buildPrompt({ id: 'rabc12345xyz', lane: 'newproduct', request: '', fields: { folder: 'PU Leather Tote Bag' } });
  assert.ok(n.includes('Folder: PU Leather Tote Bag.'));
  assert.throws(() => buildPrompt({ id: 'r1', lane: 'nope' }));
});

test('fields are checked: unknown keys dropped, numbers clamped, selects limited to their options, text cleaned', () => {
  assert.deepEqual(fieldsOf('winners', { winner: ' 290-H5\n', versions: 99, evil: 'x' }), { winner: '290-H5', versions: 12 });
  assert.deepEqual(fieldsOf('ideas', { product: 'Not a bag', statics: -3, videos: '2' }), { statics: 0, videos: 2 });
  assert.deepEqual(fieldsOf('review', { week: '2026-12-14' }), { week: '2026-12-14' });
  assert.deepEqual(fieldsOf('review', { week: 'monday' }), {});
  assert.deepEqual(fieldsOf('nope', { a: 1 }), {});
});

test('settings: defaults, clamping, review cap always 0, bad dispatcher values ignored', () => {
  const s = settingsOf(null);
  assert.deepEqual(s.daily, { enabled: true, winners: 1, versions: 8, statics: 4 });
  assert.equal(s.caps.daily, 20);
  const m = mergeSettings(s, { daily: { enabled: false, winners: 9, versions: 1, statics: 'x' }, caps: { daily: 35, review: 50 }, weekCeiling: -5, branch: 'bad branch!', envId: 'env_ABC123def', permMode: 'bypass' });
  assert.deepEqual(m.daily, { enabled: false, winners: 3, versions: 4, statics: 4 });
  assert.equal(m.caps.daily, 35); assert.equal(m.caps.review, 0); assert.equal(m.weekCeiling, 0);
  assert.equal(m.branch, s.branch); assert.equal(m.envId, 'env_ABC123def'); assert.equal(m.permMode, 'auto');
});

test('runs: the queue and the status file merge into one list', () => {
  const q = [
    { id: 'raaaaaaaa1', lane: 'winners', createdAt: NOW - 3000, cancelled: false, request: 'a', cap: 30 },
    { id: 'raaaaaaaa2', lane: 'ideas', createdAt: NOW - 2000, cancelled: true, request: 'b', cap: 250 },
    { id: 'raaaaaaaa3', lane: 'statics', createdAt: NOW - 1000, cancelled: false, request: 'c', cap: 40 },
  ];
  const st = { runs: {
    raaaaaaaa1: { status: 'done', sessionId: 'session_01X', result: { batch: 'B070', link: 'https://drive.google.com/drive/folders/abc', summary: 'ok', credits: 4 } },
    raaaaaaaa3: { status: 'running', sessionId: 'not a session' },
    'daily-2026-12-22': { status: 'done', lane: 'daily', request: 'Daily batch 2026-12-22', startedAt: NOW - 864e5, result: { link: 'javascript:alert(1)' } },
  } };
  const r = mergeRuns(q, st);
  assert.deepEqual(r.map(x => [x.id, x.status]), [['raaaaaaaa3', 'running'], ['raaaaaaaa2', 'cancelled'], ['raaaaaaaa1', 'done'], ['daily-2026-12-22', 'done']]);
  assert.equal(r[0].sessionId, null, 'a bad session id is dropped');
  assert.equal(r[2].result.link, 'https://drive.google.com/drive/folders/abc');
  assert.equal(r[3].result.link, null, 'only Drive links');
  assert.equal(r[3].scheduled, true);
  assert.equal(reservedThisWeek(r, NOW), 4 + 40, 'finished runs count their credits, cancelled none');
});

test('ids, titles and the next daily run', () => {
  assert.ok(validRunId(newRunId(NOW)));
  assert.ok(validRunId('daily-2026-12-23'));
  for (const bad of ['../x', 'r1', 'daily-x', 'R0000000000', 'rabc/def12']) assert.ok(!validRunId(bad), bad);
  assert.equal(nextDaily(NOW), Date.UTC(2026, 11, 23, 18, 13));
  assert.equal(nextDaily(Date.UTC(2026, 11, 23, 19, 0)), Date.UTC(2026, 11, 24, 18, 13));
  assert.equal(runTitle('winners', '', { winner: '290-H5' }), 'Dashboard · Winning ad → versions · winner 290-H5; 8 versions');
});

// ---------------------------------------------------------------- the three-pipeline model (2026-12-26)
import { ideasSchedule, clientRun, clientSettings, deliveredThisWeek, scheduledLane, DEFAULTS, PRODUCTS } from '../api/_lib/lanes.js';

test('ideas settings: defaults, clamping, the rotation only takes known bags and never ends up empty', () => {
  const s = settingsOf(null);
  assert.deepEqual(s.ideas, { enabled: true, everyDays: 3, products: ['Hobo Bag', 'Vintage Bag', 'Hobo 2.0', 'Hobo Bag 3-Piece Set'], projects: 2, statics: 6 });
  assert.equal(s.caps.ideas, 120);
  for (const p of s.ideas.products) assert.ok(PRODUCTS.includes(p), p);
  const m = mergeSettings(s, { ideas: { enabled: false, everyDays: 7, projects: 9, statics: -1, products: ['Vintage Bag', 'Nope', 'Hobo Bag'] }, caps: { ideas: 90 } });
  assert.deepEqual(m.ideas, { enabled: false, everyDays: 3, products: ['Vintage Bag', 'Hobo Bag'], projects: 3, statics: 0 }, 'the order given, unknown bags dropped');
  assert.equal(mergeSettings(s, { ideas: { everyDays: 1 } }).ideas.everyDays, 2);
  assert.deepEqual(mergeSettings(s, { ideas: { products: [] } }).ideas.products, s.ideas.products, 'an empty choice keeps the current bags');
  assert.equal(m.caps.ideas, 90);
  assert.deepEqual(Object.keys(clientSettings(m)).sort(), ['daily', 'ideas'], 'the client sees the schedules only');
});

test('scheduled run ids and their lanes', () => {
  for (const id of ['ideas-2026-12-27', 'ideas-2026-12-27-b', 'daily-2026-12-27']) assert.ok(validRunId(id), id);
  for (const id of ['ideas-2026-12', 'weekly-2026-12-27', 'ideas-2026-12-27-TOOLONGSUFFIX1']) assert.ok(!validRunId(id), id);
  assert.equal(scheduledLane('ideas-2026-12-27'), 'ideas'); assert.equal(scheduledLane('daily-2026-12-27'), 'daily'); assert.equal(scheduledLane('rabc12345xyz'), null);
});

test('the New ideas schedule: every N days after the last ideas run, the next bag in turn (control_sync.py due ideas has the same rules)', () => {
  const D = (d, h = 1) => Date.parse(d + 'T00:00:00Z') + h * 3600e3;
  const runs = mergeRuns([], { runs: {
    'ideas-2026-12-20': { lane: 'ideas', status: 'done', product: 'Hobo Bag', startedAt: D('2026-12-20') },
    'ideas-2026-12-23': { status: 'failed', product: 'Vintage Bag', startedAt: D('2026-12-23') },     // failed: does not count
    'daily-2026-12-24': { status: 'done', startedAt: D('2026-12-24') },
  } });
  let s = ideasSchedule(runs, null, D('2026-12-22', 10));
  assert.deepEqual(s, { enabled: true, everyDays: 3, last: '2026-12-20', due: false, product: 'Vintage Bag', nextDate: '2026-12-23' });
  s = ideasSchedule(runs, null, D('2026-12-24', 10));
  assert.equal(s.due, true); assert.equal(s.nextDate, '2026-12-24', 'due today, before the 18:13 UTC slot');
  assert.equal(ideasSchedule(runs, null, D('2026-12-24', 20)).nextDate, '2026-12-25', 'after the slot: tomorrow');
  assert.equal(ideasSchedule(runs, { ideas: { everyDays: 2 } }, D('2026-12-21', 10)).nextDate, '2026-12-22');
  const wrap = mergeRuns([], { runs: { 'ideas-2026-12-20': { status: 'running', product: 'Hobo Bag 3-Piece Set', startedAt: D('2026-12-20') } } });
  assert.equal(ideasSchedule(wrap, null, D('2026-12-21')).product, 'Hobo Bag', 'wraps around');
  assert.deepEqual(ideasSchedule([], null, D('2026-12-27', 5)), { enabled: true, everyDays: 3, last: null, due: true, product: 'Hobo Bag', nextDate: '2026-12-27' });
  const off = ideasSchedule(runs, { ideas: { enabled: false } }, D('2027-01-30'));
  assert.equal(off.due, false); assert.equal(off.nextDate, null);
});

test('runs the schedules start themselves show with their lane; the client view of a run has no cap or credits', () => {
  const r = mergeRuns([], { runs: {
    'ideas-2026-12-26': { status: 'done', product: 'Vintage Bag', startedAt: NOW, result: { batch: 'B065', link: 'https://drive.google.com/drive/folders/x', ads: '14', credits: 64 } },
    'daily-2026-12-26': { status: 'running', startedAt: NOW - 1 },
  } });
  assert.deepEqual(r.map(x => [x.id, x.lane, x.scheduled]), [['ideas-2026-12-26', 'ideas', true], ['daily-2026-12-26', 'daily', true]]);
  assert.equal(r[0].product, 'Vintage Bag'); assert.equal(r[0].result.ads, 14);
  const c = clientRun({ ...r[0], cap: 120 });
  assert.equal('cap' in c, false); assert.equal('credits' in c.result, false); assert.equal(c.result.ads, 14);
  assert.deepEqual(deliveredThisWeek(r, NOW + 1000), { runs: 1, batches: 1, ads: 14 });
  assert.deepEqual(deliveredThisWeek([], NOW), { runs: 0, batches: 0, ads: null });
});

test('the automatic New ideas run queued by hand: research first, the bag in turn, the schedule numbers', () => {
  const p = buildPrompt({ id: 'rabc12345xyz', lane: 'ideas', auto: true, fields: { product: 'Hobo 2.0', videos: 2, statics: 6 }, settings: null });
  assert.ok(p.includes('Pipeline: NEW IDEAS, the automatic run (every 3 days'));
  assert.ok(p.includes("competitors' ads that are winning now") && p.includes('meta_ads_read'));
  assert.ok(p.includes('Bag: Hobo 2.0. Video projects: 2 (4 hook versions each). Statics: 6. The whole batch is capped at 120 credits.'));
  assert.ok(p.includes('Understood as: the automatic New ideas run: Hobo 2.0; 2 video projects; 6 statics.'));
  assert.ok(p.includes(`--ads <number of ad files uploaded>`));
  assert.equal(runTitle('ideas', '', { product: 'Hobo 2.0' }, true), 'Dashboard · New ideas · automatic run: Hobo 2.0');
});
