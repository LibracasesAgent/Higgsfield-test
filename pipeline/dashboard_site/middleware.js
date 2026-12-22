// Login in front of the whole dashboard (page and /api/data). Vercel Routing Middleware, no packages.
// Project environment variables: DASH_USER, DASH_PASS, DASH_SECRET (signs the 30-day login cookie).
export const config = { matcher: '/((?!favicon\\.ico).*)' };

const COOKIE = 'lc_dash', DAYS = 30, enc = new TextEncoder();

async function sign(msg) {
  const key = await crypto.subtle.importKey('raw', enc.encode(process.env.DASH_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const s = await crypto.subtle.sign('HMAC', key, enc.encode(msg));
  return [...new Uint8Array(s)].map(b => b.toString(16).padStart(2, '0')).join('');
}
function same(a, b) {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
async function loggedIn(req) {
  const c = (req.headers.get('cookie') || '').split(/;\s*/).find(x => x.startsWith(COOKIE + '='));
  if (!c) return false;
  const [exp, sig] = c.slice(COOKIE.length + 1).split('.');
  if (!exp || !sig || +exp < Date.now() / 1000) return false;
  return same(sig, await sign(exp));
}
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function page(error, user) {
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
<h1>Sign in</h1><p class="sub">The AI agent ads dashboard</p>
${error ? '<p class="err" role="alert">That username or password is not right. Try again.</p>' : ''}
<label for="u">Username</label><input id="u" name="user" autocomplete="username" autocapitalize="none" spellcheck="false" required value="${esc(user || '')}"${user ? '' : ' autofocus'}>
<label for="p">Password</label><input id="p" name="pass" type="password" autocomplete="current-password" required${user ? ' autofocus' : ''}>
<button type="submit">Sign in</button>
</form>
<p class="foot">You stay signed in on this device for ${DAYS} days.</p>
</main></body></html>`;
  return new Response(html, { status: error ? 401 : 200, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
}

export default async function middleware(req) {
  const url = new URL(req.url);
  const { DASH_USER, DASH_PASS, DASH_SECRET } = process.env;
  if (!DASH_USER || !DASH_PASS || !DASH_SECRET) return new Response('Login is not set up.', { status: 503 });
  const cookie = v => `${COOKIE}=${v}; Path=/; Max-Age=${v ? DAYS * 86400 : 0}; HttpOnly; Secure; SameSite=Lax`;

  if (url.pathname === '/logout')
    return new Response(null, { status: 303, headers: { location: '/login', 'set-cookie': cookie(''), 'cache-control': 'no-store' } });

  if (url.pathname === '/login') {
    if (req.method === 'POST') {
      const f = await req.formData();
      const u = String(f.get('user') || '').trim(), p = String(f.get('pass') || '');
      if (same(u.toLowerCase(), DASH_USER.toLowerCase()) && same(p, DASH_PASS)) {
        const exp = String(Math.floor(Date.now() / 1000) + DAYS * 86400);
        return new Response(null, { status: 303, headers: { location: '/', 'set-cookie': cookie(exp + '.' + await sign(exp)), 'cache-control': 'no-store' } });
      }
      await new Promise(r => setTimeout(r, 700));
      return page(true, u);
    }
    if (await loggedIn(req)) return new Response(null, { status: 303, headers: { location: '/' } });
    return page(false);
  }

  if (await loggedIn(req)) return new Response(null, { headers: { 'x-middleware-next': '1' } });
  if (url.pathname.startsWith('/api/'))
    return new Response('{"error":"login required"}', { status: 401, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
  return new Response(null, { status: 303, headers: { location: '/login', 'cache-control': 'no-store' } });
}
