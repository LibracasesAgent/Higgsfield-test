// Small helpers for the API functions (Node). Plain Node http calls only, so they run the same on Vercel and locally.
import { roleFrom, adminOn } from './auth.js';
import { openStore, PATHS } from './store.js';

export function send(res, status, obj) {
  res.statusCode = status;
  res.setHeader('content-type', 'application/json; charset=utf-8');
  res.setHeader('cache-control', 'no-store');
  res.end(JSON.stringify(obj));
}

// The request's JSON body (Vercel may have parsed it already), at most 64 KB.
export async function body(req) {
  let b;
  try { b = req.body; } catch { throw Object.assign(new Error('bad json'), { status: 400 }); }
  if (b && typeof b === 'object' && !(b instanceof Uint8Array)) return b;
  let text = typeof b === 'string' ? b : b instanceof Uint8Array ? Buffer.from(b).toString('utf8') : null;
  if (text == null) {
    const chunks = []; let n = 0;
    for await (const c of req) { n += c.length; if (n > 65536) throw Object.assign(new Error('too large'), { status: 413 }); chunks.push(c); }
    text = Buffer.concat(chunks).toString('utf8');
  }
  try { return text ? JSON.parse(text) : {}; } catch { throw Object.assign(new Error('bad json'), { status: 400 }); }
}

// A cross-site form or script cannot use the login cookie to change anything (SameSite=Lax already stops most of it).
function sameOrigin(req) {
  const o = req.headers.origin;
  if (!o) return true;
  try { return new URL(o).host === req.headers.host; } catch { return false; }
}

// Checks the method and the login; sends the error and returns null when the call may not go on.
export async function gate(req, res, { method = 'GET', admin = false } = {}) {
  if (req.method !== method) { res.setHeader('allow', method); send(res, 405, { error: 'method not allowed' }); return null; }
  const role = await roleFrom(req.headers.cookie, process.env);
  if (!role) { send(res, 401, { error: 'login required' }); return null; }
  if (method !== 'GET' && !sameOrigin(req)) { send(res, 403, { error: 'cross-site request refused' }); return null; }
  if (admin && role !== 'admin') { send(res, 403, { error: 'Only the team login can start or change runs.' }); return null; }
  return role;
}

// Requests can be sent only with an admin login set up and a store connected.
export async function requestsState(env = process.env) {
  if (!adminOn(env)) return { on: false, why: 'no-admin', store: null };
  const store = await openStore(env);
  if (!store) return { on: false, why: 'no-store', store: null };
  return { on: true, why: null, store };
}

// The agents' status file: public JSON in Google Drive that pipeline/control_sync.py rewrites.
export async function readStatus(env = process.env) {
  const url = env.CONTROL_STATUS_URL;
  if (!url) return { ok: false, why: 'not-set-up', data: null };
  try {
    const r = await fetch(url, { cache: 'no-store', redirect: 'follow' });
    if (!r.ok) throw new Error('status file ' + r.status);
    const data = await r.json();
    if (!data || typeof data !== 'object') throw new Error('status file is not JSON');
    return { ok: true, why: null, data };
  } catch (e) {
    return { ok: false, why: String(e.message || e).slice(0, 120), data: null };
  }
}

export async function readQueue(store) {
  const q = store ? await store.read(PATHS.queue) : null;
  return Array.isArray(q?.data) ? q.data : [];
}

export async function readSettings(store) {
  const s = store ? await store.read(PATHS.settings) : null;
  return s?.data || null;
}

export function fail(res, e) {
  const status = e && e.status ? e.status : 500;
  if (status === 500) console.error(e);
  send(res, status, { error: status === 500 ? 'Something went wrong. Try again in a minute.' : String(e.message || e) });
}
