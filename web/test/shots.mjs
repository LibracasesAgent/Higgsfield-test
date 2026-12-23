#!/usr/bin/env node
// Screenshots of the site on the local server, with demo runs in every state (made through the real APIs and
// pipeline/control_sync.py --local): login, Results with the navigation, Pipelines as client and as team,
// at 1440 px, 720 px and 390 px (phone), plus dark mode and "requests off".
//
//   node web/test/shots.mjs [--out /tmp/run/web-shots] [--dash-data FILE]
import { createRequire } from 'node:module';
import { mkdir, mkdtemp, readFile, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { start, DEV_LOGINS } from '../dev/server.mjs';

const { chromium } = createRequire(import.meta.url)('playwright');   // installed globally (NODE_PATH), not a site dependency
const REPO = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = arg('--out', '/tmp/run/web-shots');
const DASH = arg('--dash-data', null);
await mkdir(OUT, { recursive: true });

const sync = (dir, ...a) => execFileSync('python3', [join(REPO, 'pipeline', 'control_sync.py'), '--local', dir, ...a], { encoding: 'utf8' });

async function seed(base, dir, cookie) {
  const post = (path, body) => fetch(base + path, { method: 'POST', headers: { cookie, origin: base, 'content-type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());
  const H = 3600e3, now = Date.now();
  const q = [
    [{ lane: 'winners', request: '12 versions of 339-H5', fields: { winner: '339-H5', versions: 12 } }, 30 * H],
    [{ lane: 'review', request: 'Weekly review for the week of Dec 14', fields: { week: '2026-12-14' } }, 26 * H],
    [{ lane: 'statics', request: '8 Christmas statics for the Hobo 2.0', fields: { product: 'Hobo 2.0', theme: 'Christmas', statics: 8 } }, 7 * H],
    [{ lane: 'ideas', request: 'A story where someone bumps into her in a crowd and her phone is still safe', fields: { product: 'Hobo Bag', videos: 2, statics: 4 } }, 2.2 * H],
    [{ lane: 'newproduct', request: 'New product ad sets for the PU Leather Tote Bag', fields: { folder: 'PU Leather Tote Bag' } }, 0.3 * H],
  ];
  const ids = [];
  for (const [b] of q) ids.push((await post('/api/runs', b)).id);
  sync(dir, 'set', ids[0], '--status', 'running', '--session', 'session_01DemoWinner339');
  sync(dir, 'result', ids[0], '--status', 'done', '--batch', 'B067', '--link', 'https://drive.google.com/drive/folders/demo-B067', '--summary', '12 versions of 339-H5, each opening differently; the creator\'s voice kept.', '--credits', '0');
  sync(dir, 'set', ids[1], '--status', 'running', '--session', 'session_01DemoReview');
  sync(dir, 'result', ids[1], '--status', 'done', '--summary', 'Report written; two hook rules added to the rulebook. No ads made.', '--credits', '0');
  sync(dir, 'set', ids[2], '--status', 'needs_attention', '--session', 'session_01DemoStatics', '--note', 'Two of the 8 statics failed the word check; the other 6 are in Drive.');
  sync(dir, 'set', ids[3], '--status', 'running', '--session', 'session_01DemoIdeas');
  for (const [d, batch, sum, cr] of [['2026-12-22', 'B068', '8 new versions of 290-H5 (the daughter story) and 4 poster statics.', 0], ['2026-12-21', 'B066', '8 versions of 142-H1 and 4 poster statics.', 2], ['2026-12-20', 'B064', '8 versions of 290-H5 and 4 poster statics.', 1.5]]) {
    sync(dir, 'set', 'daily-' + d, '--status', 'running', '--request', 'Daily batch ' + d, '--session', 'session_01DemoDaily' + d.slice(-2));
    sync(dir, 'result', 'daily-' + d, '--status', 'done', '--batch', batch, '--link', 'https://drive.google.com/drive/folders/demo-' + batch, '--summary', sum, '--credits', String(cr));
  }
  sync(dir, 'balance', '1284');
  // spread the times out like a real week
  const qf = join(dir, 'control', 'queue.json'), sf = join(dir, 'status.json');
  const queue = JSON.parse(await readFile(qf, 'utf8')), st = JSON.parse(await readFile(sf, 'utf8'));
  q.forEach(([, ago], i) => { queue[i].createdAt = now - ago; const r = st.runs[ids[i]]; if (r) { r.createdAt = now - ago; if (r.startedAt) r.startedAt = now - ago + 0.6 * H; } });
  for (const [d, h] of [['2026-12-22', 20], ['2026-12-21', 44], ['2026-12-20', 68]]) { const r = st.runs['daily-' + d]; r.createdAt = r.startedAt = now - h * H; r.finishedAt = now - (h - 1.5) * H; }
  st.balance.at = now - 0.4 * H;
  await writeFile(qf, JSON.stringify(queue)); await writeFile(sf, JSON.stringify(st));
}

const browser = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: 'localhost,127.0.0.1' } : undefined });
const shots = [];
async function shoot(base, cookie, path, name, { width, height = 900, full = true, dark = false } = {}) {
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1, colorScheme: dark ? 'dark' : 'light', isMobile: width < 500, hasTouch: width < 500 });
  if (cookie) { const [k, v] = cookie.split('='); await ctx.addCookies([{ name: k, value: v, url: base }]); }
  const page = await ctx.newPage();
  await page.goto(base + path, { waitUntil: 'domcontentloaded' });
  await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  const file = join(OUT, name + '.png');
  await page.screenshot({ path: file, fullPage: full });
  shots.push(file);
  await ctx.close();
}
async function cookieFor(base, [user, pass]) {
  const r = await fetch(base + '/login', { method: 'POST', body: new URLSearchParams({ user, pass }), redirect: 'manual' });
  return r.headers.get('set-cookie').split(';')[0];
}

const dir = await mkdtemp(join(tmpdir(), 'lc-shots-'));
let s = await start({ dir, dashData: DASH });
try {
  const client = await cookieFor(s.base, DEV_LOGINS.client), team = await cookieFor(s.base, DEV_LOGINS.admin);
  await seed(s.base, dir, team);
  await shoot(s.base, null, '/login', 'login-1440', { width: 1440, full: false });
  await shoot(s.base, null, '/login', 'login-390', { width: 390, height: 844, full: false });
  await shoot(s.base, client, '/', 'results-1440', { width: 1440, full: false });
  await shoot(s.base, client, '/', 'results-390', { width: 390, height: 844, full: false });
  await shoot(s.base, client, '/control', 'pipelines-client-1440', { width: 1440 });
  await shoot(s.base, client, '/control', 'pipelines-client-390', { width: 390, height: 844 });
  await shoot(s.base, team, '/control', 'pipelines-admin-1440', { width: 1440 });
  await shoot(s.base, team, '/control', 'pipelines-admin-390', { width: 390, height: 844 });
  await shoot(s.base, team, '/control', 'pipelines-admin-720', { width: 720 });
  await shoot(s.base, client, '/', 'results-720', { width: 720, full: false });
  await shoot(s.base, team, '/control', 'pipelines-admin-1440-dark', { width: 1440, dark: true });
  await s.close();
  s = await start({ dir, dashData: DASH, admin: false });
  await shoot(s.base, await cookieFor(s.base, DEV_LOGINS.client), '/control', 'pipelines-requests-off-1440', { width: 1440, full: false, height: 1100 });
} finally { await s.close(); await browser.close(); await rm(dir, { recursive: true, force: true }); }
console.log(shots.join('\n'));
