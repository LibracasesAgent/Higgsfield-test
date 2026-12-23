// Login in front of the whole site (Results, Pipelines, their data and APIs). Vercel Routing Middleware, no packages.
// Project environment variables: DASH_USER, DASH_PASS (the client login), DASH_SECRET (signs the 30-day login cookie),
// and optionally ADMIN_USER, ADMIN_PASS (the team login that may queue and cancel runs and change the daily settings).
// The role sits inside the signed cookie (api/_lib/auth.js); a cookie from before roles stays valid as a client.
import { cookieValue, roleFrom, checkLogin, setCookie, loginOn, DAYS } from './api/_lib/auth.js';

export const config = { matcher: '/((?!favicon\\.ico).*)' };

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Where to go after signing in: a path on this site only.
function safeNext(n) {
  n = String(n || '');
  if (!/^\/(?![\/\\])[A-Za-z0-9\-._~\/?=&#%]*$/.test(n) || /^\/(login|logout)\b/.test(n)) return '/';
  return n;
}

function page(error, user, next) {
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sign in · Libra Cases AI agent ads</title><meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px 16px;background:#0f1317;color:#eef1f4;font:15px/1.5 Inter,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased;position:relative;overflow-x:hidden}
body::before{content:"";position:fixed;inset:0;background:radial-gradient(760px 380px at 88% -10%,rgba(226,114,80,.32),transparent 62%),radial-gradient(700px 360px at 0% 110%,rgba(74,159,214,.30),transparent 62%);pointer-events:none}
main{position:relative;width:100%;max-width:400px}
.logo{display:flex;align-items:center;gap:12px;margin-bottom:28px}
.logo b{width:32px;height:32px;border-radius:9px;background:#eef1f4;color:#0f1317;display:grid;place-items:center;font-weight:700}
.logo span{font-weight:700;font-size:13px;letter-spacing:.16em}
.card{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:30px 28px;backdrop-filter:blur(8px)}
h1{font-size:26px;letter-spacing:-.025em;margin:0}
p.sub{color:rgba(238,241,244,.65);margin:6px 0 24px}
label{display:block;font-size:13px;font-weight:500;color:rgba(238,241,244,.8);margin:0 0 6px}
input{width:100%;height:46px;padding:0 14px;border-radius:11px;border:1px solid rgba(255,255,255,.16);background:rgba(0,0,0,.25);color:#fff;font:15px Inter,system-ui,sans-serif;margin-bottom:16px}
input:focus{outline:2px solid #4a9fd6;outline-offset:1px;border-color:transparent}
button{width:100%;height:48px;border:0;border-radius:11px;background:#eef1f4;color:#0f1317;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;margin-top:6px}
button:hover{background:#fff}
.err{background:rgba(240,112,95,.14);border:1px solid rgba(240,112,95,.4);color:#ffb4a8;border-radius:10px;padding:10px 12px;font-size:13.5px;margin:0 0 18px}
.foot{font-size:12.5px;color:rgba(238,241,244,.45);margin-top:18px;text-align:center}
</style></head><body><main>
<div class="logo"><b>L</b><span>LIBRA CASES</span></div>
<form class="card" method="post" action="/login">
<h1>Sign in</h1><p class="sub">The AI agent ads: results and pipelines</p>
${error ? '<p class="err" role="alert">That username or password is not right. Try again.</p>' : ''}
<input type="hidden" name="next" value="${esc(safeNext(next))}">
<label for="u">Username</label><input id="u" name="user" autocomplete="username" autocapitalize="none" spellcheck="false" required value="${esc(user || '')}"${user ? '' : ' autofocus'}>
<label for="p">Password</label><input id="p" name="pass" type="password" autocomplete="current-password" required${user ? ' autofocus' : ''}>
<button type="submit">Sign in</button>
</form>
<p class="foot">You stay signed in on this device for ${DAYS} days.</p>
</main></body></html>`;
  return new Response(html, { status: error ? 401 : 200, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
}

const go = (location, extra = {}) => new Response(null, { status: 303, headers: { location, 'cache-control': 'no-store', ...extra } });

export default async function middleware(req) {
  const url = new URL(req.url);
  const env = process.env;
  if (!loginOn(env)) return new Response('Login is not set up.', { status: 503 });

  if (url.pathname === '/logout') return go('/login', { 'set-cookie': setCookie('') });

  if (url.pathname === '/login') {
    if (req.method === 'POST') {
      const f = await req.formData();
      const u = String(f.get('user') || '').trim(), p = String(f.get('pass') || ''), next = safeNext(f.get('next'));
      const role = checkLogin(u, p, env);
      if (role) return go(next, { 'set-cookie': setCookie(await cookieValue(role, env)) });
      await new Promise(r => setTimeout(r, 700));
      return page(true, u, next);
    }
    if (await roleFrom(req.headers.get('cookie'), env)) return go(safeNext(url.searchParams.get('next')));
    return page(false, '', url.searchParams.get('next'));
  }

  if (await roleFrom(req.headers.get('cookie'), env)) return new Response(null, { headers: { 'x-middleware-next': '1' } });
  if (url.pathname.startsWith('/api/'))
    return new Response('{"error":"login required"}', { status: 401, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
  const here = url.pathname + url.search;
  return go(here === '/' ? '/login' : '/login?next=' + encodeURIComponent(here));
}
