// The login cookie and its roles. Used by middleware.js (Edge) and by the API functions (Node): Web Crypto only, no packages.
//
//   cookie lc_dash = "<exp>.<role>.<sig>"     role "client" or "admin", exp = unix seconds
//   sig = hex HMAC-SHA256(DASH_SECRET, "<exp>.client")  or  (DASH_SECRET, "<exp>.admin.<admin fingerprint>")
//
// The admin fingerprint is an HMAC of ADMIN_USER and ADMIN_PASS, so changing the admin password (or removing ADMIN_USER /
// ADMIN_PASS) signs every admin out. A cookie from before roles ("<exp>.<sig>", sig over "<exp>") stays valid as a client
// until it expires.
export const COOKIE = 'lc_dash';
export const DAYS = 30;
export const ROLES = ['client', 'admin'];

const enc = new TextEncoder();

export async function hmac(secret, msg) {
  const key = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const s = await crypto.subtle.sign('HMAC', key, enc.encode(msg));
  return [...new Uint8Array(s)].map(b => b.toString(16).padStart(2, '0')).join('');
}

// Constant-time compare of two strings.
export function same(a, b) {
  a = String(a); b = String(b);
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

export const loginOn = env => !!(env.DASH_USER && env.DASH_PASS && env.DASH_SECRET);
export const adminOn = env => !!(env.ADMIN_USER && env.ADMIN_PASS && env.DASH_SECRET);

async function adminPrint(env) {
  if (!adminOn(env)) return null;
  return (await hmac(env.DASH_SECRET, `admin:${env.ADMIN_USER.trim().toLowerCase()}:${env.ADMIN_PASS}`)).slice(0, 16);
}

async function message(exp, role, env) {
  if (role === 'client') return `${exp}.client`;
  if (role === 'admin') {
    const fp = await adminPrint(env);
    return fp ? `${exp}.admin.${fp}` : null;
  }
  return null;
}

// The cookie value for a role, valid for DAYS days from now.
export async function cookieValue(role, env, now = Date.now()) {
  const exp = String(Math.floor(now / 1000) + DAYS * 86400);
  const msg = await message(exp, role, env);
  if (!msg) throw new Error('no such role: ' + role);
  return `${exp}.${role}.${await hmac(env.DASH_SECRET, msg)}`;
}

// The role a Cookie header carries ("client" / "admin"), or null when there is no valid, unexpired login.
export async function roleFrom(cookieHeader, env, now = Date.now()) {
  if (!env.DASH_SECRET) return null;
  const c = String(cookieHeader || '').split(/;\s*/).find(x => x.startsWith(COOKIE + '='));
  if (!c) return null;
  const parts = c.slice(COOKIE.length + 1).split('.');
  let exp, role, sig, msg;
  if (parts.length === 2) {                       // before roles: "<exp>.<sig>", a client
    [exp, sig] = parts; role = 'client'; msg = exp;
  } else if (parts.length === 3) {
    [exp, role, sig] = parts;
    if (!ROLES.includes(role)) return null;
    msg = await message(exp, role, env);
    if (!msg) return null;                        // an admin cookie while no admin login is set up
  } else return null;
  if (!/^\d{1,12}$/.test(exp) || !sig || +exp < now / 1000) return null;
  return same(sig, await hmac(env.DASH_SECRET, msg)) ? role : null;
}

// Which role a username + password signs in as (the admin login first), or null.
export function checkLogin(user, pass, env) {
  const u = String(user || '').trim().toLowerCase(), p = String(pass || '');
  if (adminOn(env) && same(u, env.ADMIN_USER.trim().toLowerCase()) && same(p, env.ADMIN_PASS)) return 'admin';
  if (loginOn(env) && same(u, env.DASH_USER.trim().toLowerCase()) && same(p, env.DASH_PASS)) return 'client';
  return null;
}

export function setCookie(value) {
  return `${COOKIE}=${value}; Path=/; Max-Age=${value ? DAYS * 86400 : 0}; HttpOnly; Secure; SameSite=Lax`;
}
