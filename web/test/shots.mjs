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
import { start, DEV_LOGINS } from '../dev/server.mjs';

const { chromium } = createRequire(import.meta.url)('playwright');   // installed globally (NODE_PATH), not a site dependency
const REPO = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = arg('--out', '/tmp/run/web-shots');
const DASH = arg('--dash-data', null);
await mkdir(OUT, { recursive: true });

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

const dir = await mkdtemp(join(tmpdir(), 'lc-shots-')), empty = await mkdtemp(join(tmpdir(), 'lc-empty-'));
let s = await start({ dir, dashData: DASH, demo: true });          // demo runs: dev/seed.mjs, local only
try {
  const client = await cookieFor(s.base, DEV_LOGINS.client), team = await cookieFor(s.base, DEV_LOGINS.admin);
  await shoot(s.base, null, '/login', 'login-1440', { width: 1440, full: false });
  await shoot(s.base, null, '/login', 'login-390', { width: 390, height: 844, full: false });
  await shoot(s.base, client, '/', 'results-1440', { width: 1440, full: false });
  await shoot(s.base, client, '/', 'results-390', { width: 390, height: 844, full: false });
  await shoot(s.base, client, '/control', 'pipelines-client-1440', { width: 1440 });
  await shoot(s.base, client, '/control', 'pipelines-client-390', { width: 390, height: 844 });
  await shoot(s.base, team, '/control', 'pipelines-team-1440', { width: 1440 });
  await shoot(s.base, team, '/control', 'pipelines-team-390', { width: 390, height: 844 });
  await shoot(s.base, team, '/control', 'pipelines-team-720', { width: 720 });
  await shoot(s.base, team, '/control', 'pipelines-team-1440-dark', { width: 1440, dark: true });
  await s.close();
  s = await start({ dir: empty, dashData: DASH });                  // what production shows before the agents write anything
  await shoot(s.base, await cookieFor(s.base, DEV_LOGINS.client), '/control', 'pipelines-client-empty-1440', { width: 1440, full: false, height: 1300 });
  await s.close();
  s = await start({ dir, dashData: DASH, admin: false });
  await shoot(s.base, await cookieFor(s.base, DEV_LOGINS.client), '/control', 'pipelines-requests-off-1440', { width: 1440, full: false, height: 1100 });
} finally { await s.close(); await browser.close(); for (const d of [dir, empty]) await rm(d, { recursive: true, force: true }); }
console.log(shots.join('\n'));
