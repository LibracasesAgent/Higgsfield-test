#!/usr/bin/env node
// Local stand-in for the Vercel deployment: runs middleware.js in front of every path (as Vercel Routing Middleware does),
// then the API functions (api/**, with the [id] path segment), then the static pages with clean URLs (vercel.json).
// Storage is a folder (CONTROL_STORE_DIR) and the agents' status file a local JSON file served at /__dev/status.json, the
// same file `python3 pipeline/control_sync.py --local DIR` writes.
//
//   node web/dev/server.mjs [--port 3000] [--dir /tmp/lc-dev] [--no-admin] [--dash-data FILE] [--demo]
//   --demo fills the folder with demo runs (dev/seed.mjs); without it the page shows only what is really there.
//   logins: client / client-pass, team / team-pass (local only)
import http from 'node:http';
import { readFile, mkdir, writeFile, access } from 'node:fs/promises';
import { join, dirname, extname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { seedDemo } from './seed.mjs';

const WEB = join(dirname(fileURLToPath(import.meta.url)), '..');
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon' };
const ROUTES = [
  [/^\/api\/data$/, 'api/data.js'],
  [/^\/api\/control$/, 'api/control.js'],
  [/^\/api\/settings$/, 'api/settings.js'],
  [/^\/api\/runs$/, 'api/runs/index.js'],
  [/^\/api\/runs\/([^/]+)\/cancel$/, 'api/runs/[id]/cancel.js', ['id']],
];
const PAGES = { '/': 'index.html', '/index': 'index.html', '/control': 'control.html' };

export const DEV_LOGINS = { client: ['client', 'client-pass'], admin: ['team', 'team-pass'] };

export async function start({ port = 0, dir, admin = true, dashData = null, quiet = true, demo = false } = {}) {
  dir ||= '/tmp/lc-dev';
  await mkdir(join(dir, 'control'), { recursive: true });
  const statusFile = join(dir, 'status.json');
  try { await access(statusFile); } catch { await writeFile(statusFile, JSON.stringify({ version: 1, updatedAt: Date.now(), balance: null, runs: {} })); }
  const server = http.createServer();
  await new Promise(r => server.listen(port, 'localhost', r));
  const base = `http://localhost:${server.address().port}`;
  Object.assign(process.env, {
    DASH_USER: DEV_LOGINS.client[0], DASH_PASS: DEV_LOGINS.client[1], DASH_SECRET: 'local-dev-secret-not-for-production',
    CONTROL_STORE_DIR: dir, CONTROL_STATUS_URL: base + '/__dev/status.json',
  });
  if (admin) Object.assign(process.env, { ADMIN_USER: DEV_LOGINS.admin[0], ADMIN_PASS: DEV_LOGINS.admin[1] });
  else { delete process.env.ADMIN_USER; delete process.env.ADMIN_PASS; }
  delete process.env.BLOB_READ_WRITE_TOKEN;

  const mods = new Map();
  const load = async f => { if (!mods.has(f)) mods.set(f, (await import(pathToFileURL(join(WEB, f)).href)).default); return mods.get(f); };
  const middleware = await load('middleware.js');

  server.on('request', async (req, res) => {
    try {
      const url = new URL(req.url, base);
      if (url.pathname === '/__dev/status.json') {               // plays the public Drive status file
        res.setHeader('content-type', 'application/json'); res.end(await readFile(statusFile)); return;
      }
      if (url.pathname !== '/favicon.ico') {
        const chunks = []; for await (const c of req) chunks.push(c);
        const raw = Buffer.concat(chunks);
        const wreq = new Request(url, { method: req.method, headers: Object.entries(req.headers).filter(([, v]) => v != null).map(([k, v]) => [k, Array.isArray(v) ? v.join(', ') : v]), body: ['GET', 'HEAD'].includes(req.method) ? undefined : raw });
        const mres = await middleware(wreq);
        if (!mres.headers.get('x-middleware-next')) {
          res.statusCode = mres.status;
          mres.headers.forEach((v, k) => res.setHeader(k, v));
          const sc = mres.headers.getSetCookie?.(); if (sc && sc.length) res.setHeader('set-cookie', sc);
          res.end(Buffer.from(await mres.arrayBuffer()));
          return;
        }
        req.body = raw.length ? raw.toString('utf8') : undefined;   // Vercel hands the functions the body; a string is fine
      }
      for (const [re, file, names] of ROUTES) {
        const m = url.pathname.match(re);
        if (!m) continue;
        req.query = Object.fromEntries(url.searchParams);
        (names || []).forEach((n, i) => { req.query[n] = decodeURIComponent(m[i + 1]); });
        if (file === 'api/data.js' && dashData) { res.setHeader('content-type', 'application/json'); res.end(await readFile(dashData)); return; }
        await (await load(file))(req, res);
        return;
      }
      if (url.pathname.endsWith('.html')) { res.statusCode = 308; res.setHeader('location', url.pathname.replace(/(index)?\.html$/, '') || '/'); res.end(); return; }
      const f = PAGES[url.pathname] || (/^\/assets\/[\w.-]+$/.test(url.pathname) ? url.pathname.slice(1) : null);
      if (!f) { res.statusCode = 404; res.end('Not found'); return; }
      res.setHeader('content-type', TYPES[extname(f)] || 'application/octet-stream');
      res.setHeader('x-frame-options', 'DENY');
      res.end(await readFile(join(WEB, f)));
    } catch (e) {
      if (!quiet) console.error(e);
      if (!res.headersSent) { res.statusCode = 500; res.end('dev server error: ' + e.message); }
    }
  });
  if (demo && admin) {
    const r = await fetch(base + '/login', { method: 'POST', body: new URLSearchParams({ user: DEV_LOGINS.admin[0], pass: DEV_LOGINS.admin[1] }), redirect: 'manual' });
    await seedDemo(base, dir, r.headers.get('set-cookie').split(';')[0]);
  }
  return { base, dir, statusFile, close: () => new Promise(r => { server.closeAllConnections?.(); server.close(r); }) };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
  const s = await start({ port: Number(arg('--port', 3000)), dir: arg('--dir', '/tmp/lc-dev'), admin: !process.argv.includes('--no-admin'), dashData: arg('--dash-data', null), quiet: false, demo: process.argv.includes('--demo') });
  console.log(`${s.base}  (store ${s.dir}; logins: ${DEV_LOGINS.client.join(' / ')} and ${DEV_LOGINS.admin.join(' / ')})`);
}
