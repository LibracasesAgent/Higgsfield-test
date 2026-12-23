// Pipelines page. Everything it shows comes from GET /api/control (the queue + the agents' status file); the team login
// queues runs (POST /api/runs), cancels queued ones (POST /api/runs/<id>/cancel) and saves settings (POST /api/settings).
// No AI runs in the page: a request is queued and a Claude session picks it up within the hour.
(() => {
  const $ = id => document.getElementById(id), root = document.documentElement;
  const state = { d: null, filter: 'all', drafts: {}, busy: false, dailyDirty: false, limitsDirty: false };
  const nf = new Intl.NumberFormat('en-US', { maximumFractionDigits: 1 });
  const F = n => nf.format(n);
  try { state.drafts = JSON.parse(localStorage.getItem('lc-drafts') || '{}') || {}; } catch {}
  const saveDrafts = () => { try { localStorage.setItem('lc-drafts', JSON.stringify(state.drafts)); } catch {} };

  $('theme').addEventListener('click', () => {
    const os = matchMedia('(prefers-color-scheme: dark)').matches;
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : os;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('lc-theme', root.dataset.theme); } catch {}
  });

  // ------------------------------------------------------------------ helpers
  function el(tag, attrs, ...kids) {
    const e = document.createElement(tag);
    if (typeof attrs === 'string') e.className = attrs;
    else if (attrs) for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (k === 'html') e.innerHTML = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
    }
    for (const k of kids.flat()) if (k != null && k !== false) e.append(k instanceof Node ? k : document.createTextNode(String(k)));
    return e;
  }
  const svg = d => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('fill', 'none'); s.setAttribute('stroke', 'currentColor'); s.setAttribute('stroke-width', '1.9'); s.setAttribute('stroke-linecap', 'round'); s.setAttribute('stroke-linejoin', 'round'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = d; return s; };
  const I = {
    winners: '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
    ideas: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1.1 2.2h5c.1-1 .5-1.7 1.1-2.2A6 6 0 0 0 12 3z"/>',
    newproduct: '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    statics: '<rect x="3" y="3" width="18" height="18" rx="2.5"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/>',
    review: '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    coin: '<circle cx="12" cy="12" r="9"/><path d="M14.8 9.2A3 3 0 0 0 12 8c-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2a3 3 0 0 1-2.8-1.2M12 6.5v1.5M12 16v1.5"/>',
    lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    drive: '<path d="M8 3h8l6 11-4 7H6l-4-7z"/><path d="M8 3l6 11H2M16 3l-6 11 4 7"/>',
    ext: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    warn: '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
    send: '<path d="M4 12h15M13 6l6 6-6 6"/>',
  };
  const ACC = { winners: 'var(--s)', ideas: 'var(--v)', newproduct: 'var(--good)', statics: '#8b5cf6', review: 'var(--ink3)', daily: 'var(--s)' };
  const STATUS = { queued: 'Queued', running: 'Running', done: 'Finished', failed: 'Failed', needs_attention: 'Needs attention', cancelled: 'Cancelled', skipped: 'Skipped' };

  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const hm = d => d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  function when(ms) {
    if (!ms) return '';
    const d = new Date(ms), n = new Date(), y = new Date(n); y.setDate(n.getDate() - 1);
    const sameDay = (a, b) => a.toDateString() === b.toDateString();
    if (sameDay(d, n)) return 'Today, ' + hm(d);
    if (sameDay(d, y)) return 'Yesterday, ' + hm(d);
    return `${MON[d.getMonth()]} ${d.getDate()}, ${hm(d)}`;
  }
  function ago(ms) {
    if (!ms) return '';
    const s = Math.round((Date.now() - ms) / 1000);
    if (s < 0) { const m = Math.round(-s / 60); return m < 60 ? `in ${m}\u00a0min` : m < 90 ? 'in about an hour' : `in about ${Math.round(m / 60)}\u00a0h`; }
    if (s < 60) return 'just now';
    if (s < 3600) return `${Math.round(s / 60)} min ago`;
    if (s < 86400) return `${Math.round(s / 3600)} h ago`;
    return `${Math.round(s / 86400)} d ago`;
  }
  // "today at 6:13 PM" / "tomorrow at 6:13 PM" / "Dec 24 at 6:13 PM"
  function day(ms) {
    const d = new Date(ms), n = new Date(), t = new Date(n); t.setDate(n.getDate() + 1);
    const pre = d.toDateString() === n.toDateString() ? 'today' : d.toDateString() === t.toDateString() ? 'tomorrow' : `${MON[d.getMonth()]} ${d.getDate()}`;
    return `${pre} at ${hm(d)}`;
  }
  const sydney = ms => new Date(ms).toLocaleTimeString('en-AU', { timeZone: 'Australia/Sydney', hour: 'numeric', minute: '2-digit' }).replace(' ', '\u00a0');

  let toastT;
  function toast(text) { const t = $('toast'); t.textContent = text; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => { t.hidden = true; }, 5200); }

  async function api(path, body) {
    const r = await fetch(path, body === undefined ? { cache: 'no-store' } : { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
    if (r.status === 401) { location.href = '/login?next=' + encodeURIComponent(location.pathname); throw new Error('login'); }
    let j = {}; try { j = await r.json(); } catch {}
    if (!r.ok) throw Object.assign(new Error(j.error || 'Something went wrong. Try again.'), { status: r.status, info: j });
    return j;
  }

  // ------------------------------------------------------------------ load
  async function load() {
    try { state.d = await api('/api/control'); render(); }
    catch (e) { if (e.message !== 'login' && !state.d) $('notices').replaceChildren(note('warn', 'The pipelines could not load right now.', 'Refresh the page in a minute.')); }
  }

  const admin = () => state.d && state.d.me.role === 'admin';
  const canReq = () => state.d && state.d.me.canRequest;
  const S = () => state.d.settings;

  function render() {
    document.body.classList.toggle('admin', admin());
    renderWho(); renderNotices(); renderFacts(); renderDaily(); renderPipes(); renderRuns(); renderCredits();
  }

  function renderWho() {
    const w = $('who'); w.hidden = false;
    w.className = 'upd' + (admin() ? '' : ' client');
    w.textContent = admin() ? 'Team login' : 'Client view';
  }

  function note(kind, title, text) {
    return el('div', 'note ' + kind, svg(kind === 'warn' ? I.warn : I.info), el('div', null, el('b', null, title), ' ', text));
  }
  function renderNotices() {
    const d = state.d, n = [];
    if (!d.requests.on) {
      n.push(note('warn', 'Requests are off.', d.requests.why === 'no-admin'
        ? 'No team login is set up for this site yet, so nobody can send requests from here. Daily batches and the runs below still show.'
        : 'The run queue is not connected yet, so requests can\'t be sent from here. Daily batches and the runs below still show.'));
    } else if (!admin()) {
      n.push(note('info', 'You are seeing the client view.', 'Requests are sent by the Libra Cases team; every run and its result shows up here.'));
    }
    if (!d.status.ok && d.status.why !== 'not-set-up') n.push(note('warn', 'Run updates are late.', 'The latest status of the runs could not be read just now; it refreshes every minute.'));
    $('notices').replaceChildren(...n);
  }

  function renderFacts() {
    const d = state.d, s = S(), runs = d.runs, wk = runs.filter(r => r.createdAt >= Date.now() - 7 * 864e5);
    const count = st => wk.filter(r => r.status === st).length;
    const b = d.balance;
    const bits = [count('done') && `${count('done')} finished`, count('running') && `${count('running')} running`, count('queued') && `${count('queued')} queued`, count('needs_attention') && `${count('needs_attention')} need${count('needs_attention') === 1 ? 's' : ''} attention`].filter(Boolean);
    $('facts').replaceChildren(
      el('div', null, el('strong', 'tab', b ? F(Math.round(b.credits)) : '–'), el('span', null, 'Higgsfield credits'),
        el('small', null, b ? `Checked ${ago(b.at)} · the dispatcher checks every hour` : 'Shows once the hourly check has run')),
      el('div', null, el('strong', null, el('i', { class: s.daily.enabled ? 'on' : 'off', 'aria-hidden': 'true' }), s.daily.enabled ? 'On' : 'Off'), el('span', null, 'Daily batches'),
        el('small', null, s.daily.enabled ? `Next run ${day(d.daily.nextAt)} · ${s.daily.winners} winner${s.daily.winners > 1 ? 's' : ''} × ${s.daily.versions} versions` : 'Turned off: no daily runs until the team turns them on')),
      el('div', null, el('strong', 'tab', String(wk.length)), el('span', null, 'Runs in the last 7 days'),
        el('small', null, bits.length ? bits.join(' · ') : 'Requests and daily batches show up here')),
    );
  }

  // ------------------------------------------------------------------ daily
  const DF = ['winners', 'versions', 'statics'];
  function dailyValues() {
    const v = k => Number($('d_' + k).value);
    return { enabled: $('d_enabled').checked, winners: v('winners'), versions: v('versions'), statics: v('statics'), cap: v('cap') };
  }
  function dailySummary() {
    const v = dailyValues();
    const per = v.winners * v.versions;
    $('dailySum').replaceChildren('Each run: ', el('b', null, `${v.winners} winning video${v.winners > 1 ? 's' : ''} × ${v.versions} versions`), ` = ${per} videos, plus `,
      el('b', null, `${v.statics} poster static${v.statics === 1 ? '' : 's'}`), `, up to ${F(v.cap)} credits a day.`);
    $('d_enabled_t').textContent = v.enabled ? 'On' : 'Off';
  }
  function renderDaily() {
    const d = state.d, s = S();
    $('dailyState').textContent = s.daily.enabled ? 'On' : 'Off';
    $('dailyState').className = 'state' + (s.daily.enabled ? '' : ' off');
    const local = hm(new Date(d.daily.nextAt)), syd = sydney(d.daily.nextAt);
    const mine = Intl.DateTimeFormat().resolvedOptions().timeZone;
    $('dailyWhen').replaceChildren(svg(I.clock), 'Every day at ', el('b', null, '18:13 UTC'), ` · ${syd} in Sydney`,
      mine && !/^(UTC|Etc\/UTC|Australia\/(Sydney|Melbourne|Canberra|ACT|NSW|Victoria))$/.test(mine) ? ` · ${local} your time` : '',
      s.daily.enabled ? ` · next run ${ago(d.daily.nextAt)}` : ' · turned off');
    const ro = !canReq();
    for (const x of document.querySelectorAll('#dailyForm input, #dailyForm .num button')) x.disabled = ro;
    if (!state.dailyDirty && !document.activeElement?.closest?.('#dailyForm')) {
      $('d_enabled').checked = s.daily.enabled;
      for (const k of DF) $('d_' + k).value = s.daily[k];
      $('d_cap').value = s.caps.daily;
    }
    dailySummary();
    const daily = d.runs.filter(r => r.lane === 'daily');
    $('dailyRuns').replaceChildren(...(daily.length ? daily.slice(0, 6).map(runRow)
      : [el('div', 'empty', el('b', null, 'No daily runs yet.'), s.daily.enabled ? `The first one starts ${ago(d.daily.nextAt)}${admin() ? ', or press Run one now' : ''}.` : 'Daily batches are off.')]));
  }
  for (const b of document.querySelectorAll('#dailyForm .num button')) b.addEventListener('click', () => {
    const inp = b.parentElement.querySelector('input'), step = Number(b.dataset.step);
    const lo = Number(inp.min), hi = Number(inp.max);
    inp.value = Math.min(hi, Math.max(lo, (Number(inp.value) || 0) + step));
    state.dailyDirty = true; dailySummary();
  });
  $('dailyForm').addEventListener('input', () => { state.dailyDirty = true; dailySummary(); });
  $('dailyForm').addEventListener('submit', async e => {
    e.preventDefault();
    if (!canReq()) return;
    const v = dailyValues(), m = $('dailyMsg');
    m.className = 'msg'; m.textContent = 'Saving…';
    try {
      const r = await api('/api/settings', { daily: { enabled: v.enabled, winners: v.winners, versions: v.versions, statics: v.statics }, caps: { daily: v.cap } });
      state.d.settings = { ...state.d.settings, ...r.settings }; state.dailyDirty = false;
      m.className = 'msg ok'; m.textContent = 'Saved. The next daily run uses these.';
      render();
    } catch (err) { m.className = 'msg err'; m.textContent = err.message; }
  });
  $('dailyNow').addEventListener('click', async () => {
    if (!canReq()) return;
    const m = $('dailyMsg'); $('dailyNow').disabled = true; m.className = 'msg'; m.textContent = 'Adding to the queue…';
    try { await queue({ lane: 'daily' }); m.className = 'msg ok'; m.textContent = 'Queued: it starts within the hour.'; }
    catch (err) { m.className = 'msg err'; m.textContent = err.message; }
    finally { $('dailyNow').disabled = false; }
  });

  // ------------------------------------------------------------------ pipelines
  function draft(lane) { return (state.drafts[lane] ||= { fields: {}, text: '' }); }
  function fieldInput(lane, f, id) {
    const dv = draft(lane).fields[f.key];
    const common = { id, name: f.key, disabled: !canReq() };
    if (f.kind === 'select') {
      const s = el('select', common, el('option', { value: '' }, f.empty || 'Any'), ...f.options.map(o => el('option', { value: o }, o)));
      s.value = dv || ''; return s;
    }
    if (f.kind === 'int') return el('input', { ...common, type: 'number', inputmode: 'numeric', min: f.min, max: f.max, placeholder: f.placeholder || '', value: dv ?? '' });
    if (f.kind === 'week') return el('input', { ...common, type: 'date', value: dv || '' });
    const inp = el('input', { ...common, type: 'text', maxlength: f.max || 120, placeholder: f.placeholder || '', value: dv || '', autocomplete: 'off', spellcheck: 'false' });
    if (f.list) { const dl = el('datalist', { id: id + '_l' }, ...f.list.map(o => el('option', { value: o }))); inp.setAttribute('list', id + '_l'); return [inp, dl]; }
    return inp;
  }
  // Without the right to send (the client login, or requests off): the pipeline as a showcase, what it does and what
  // people ask it, no empty form.
  function showCard(l) {
    const cap = l.id === 'review' ? 'Spends no credits' : `Up to ${F(S().caps[l.id] ?? 0)} credits`;
    return el('div', { class: 'card pipe off', style: `--acc:${ACC[l.id]}`, 'data-lane': l.id },
      el('div', 'ph', el('span', 'pi', svg(I[l.id])), el('div', null, el('h3', null, l.name), el('p', 'tl', l.tagline || ''))),
      el('p', 'bl', l.blurb),
      el('ul', 'pts', ...(l.points || []).map(p => el('li', null, p))),
      el('span', 'exh', 'What people ask it'),
      el('ul', 'exq', ...l.examples.map(x => el('li', null, x.text))),
      el('div', 'pfoot', el('span', 'cap', svg(I.coin), cap), el('span', 'lock', svg(I.lock), 'Sent by the team')));
  }
  function pipeCard(l) {
    if (!canReq()) return showCard(l);
    const card = el('form', { class: 'card pipe', style: `--acc:${ACC[l.id]}`, novalidate: true, 'data-lane': l.id });
    const fields = el('div', 'pf');
    for (const f of l.fields) {
      const id = `f_${l.id}_${f.key}`;
      fields.append(el('label', { for: id, class: f.kind === 'text' && l.fields.length === 1 ? 'full' : null }, el('span', null, f.label), fieldInput(l.id, f, id), f.hint ? el('small', null, f.hint) : null));
    }
    const ta = el('textarea', { id: `t_${l.id}`, name: 'request', rows: 3, maxlength: 2000, placeholder: l.textPlaceholder || '', disabled: !canReq() });
    ta.value = draft(l.id).text || '';
    fields.append(el('label', { for: ta.id, class: 'full' }, el('span', null, l.textLabel || 'Request'), ta));
    const msg = el('div', { class: 'pmsg', hidden: true, role: 'status' });
    const cap = l.id === 'review' ? 'Spends no credits' : `Up to ${F(S().caps[l.id] ?? 0)} credits`;
    const send = el('button', { class: 'btn primary', type: 'submit' }, 'Send request', svg(I.send));
    card.append(
      el('div', 'ph', el('span', 'pi', svg(I[l.id])), el('div', null, el('h3', null, l.name), el('p', 'tl', l.tagline || ''))),
      el('p', 'bl', l.blurb),
      el('ul', 'pts', ...(l.points || []).map(p => el('li', null, p))),
      fields,
      el('div', 'ex', el('span', null, 'Examples'), el('div', null, ...l.examples.map(x => el('button', { type: 'button', class: 'chip', onclick: () => fill(card, l, x) }, x.text)))),
      msg,
      el('div', 'pfoot', el('span', 'cap', svg(I.coin), cap), send, el('span', 'lock', svg(I.lock), 'Sent by the team')),
    );
    card.addEventListener('input', () => { const dr = draft(l.id); dr.text = ta.value; for (const f of l.fields) dr.fields[f.key] = card.elements[f.key].value; saveDrafts(); });
    card.addEventListener('submit', e => { e.preventDefault(); submitPipe(card, l, false); });
    return card;
  }
  function fill(card, l, x) {
    if (!canReq()) { toast(`Example: “${x.text}”. Requests are sent by the team.`); return; }
    for (const f of l.fields) card.elements[f.key].value = x.fields[f.key] ?? '';
    const ta = card.querySelector('textarea'); ta.value = x.text;
    card.dispatchEvent(new Event('input')); ta.focus();
  }
  async function submitPipe(card, l, override) {
    if (!canReq() || state.busy) return;
    const fields = {}; for (const f of l.fields) fields[f.key] = card.elements[f.key].value;
    const request = card.querySelector('textarea').value.trim();
    const msg = card.querySelector('.pmsg'), btn = card.querySelector('button[type=submit]');
    if (l.needsText && !request) { show(msg, 'err', 'Describe the idea in a few words first.'); card.querySelector('textarea').focus(); return; }
    state.busy = true; btn.disabled = true; show(msg, null, '');
    try {
      await queue({ lane: l.id, request, fields, override });
      state.drafts[l.id] = { fields: {}, text: '' }; saveDrafts();
      for (const f of l.fields) card.elements[f.key].value = '';
      card.querySelector('textarea').value = '';
      show(msg, 'ok', 'Queued. It starts within the hour; Runs shows it, and links the ads when they are done.');
    } catch (err) {
      if (err.info && err.info.canOverride) {
        show(msg, 'warn', err.message + ' ');
        msg.append(el('br'), el('button', { type: 'button', class: 'btn sm', onclick: () => submitPipe(card, l, true) }, 'Send it anyway'));
      } else show(msg, 'err', err.message);
    } finally { state.busy = false; btn.disabled = false; }
  }
  function show(m, kind, text) { m.hidden = !text; m.className = 'pmsg' + (kind ? ' ' + kind : ''); m.textContent = text; }
  async function queue(body) {
    const r = await api('/api/runs', body);
    toast(`Queued: ${r.run.title.replace(/^Dashboard · /, '')}. It starts within the hour.`);
    await load();
    return r;
  }
  function renderPipes() {
    const lanes = state.d.lanes.filter(l => !l.auto);
    $('askSub').textContent = canReq()
      ? 'Three pipelines, each for one kind of job. Fill in what you know or tap an example; anything left empty gets a sensible default. A request is picked up within the hour.'
      : 'Three pipelines, each for one kind of job. The team sends a request in a sentence or two; it is picked up within the hour and the finished ads show up under Runs.';
    // keep what is being typed: only redraw when the lanes or the role change
    const key = JSON.stringify([canReq(), lanes.map(l => l.id), S().caps]);
    if ($('pipes').dataset.key === key) return;
    $('pipes').dataset.key = key;
    $('pipes').replaceChildren(...lanes.filter(l => !l.more).map(pipeCard));
    $('pipesMore').replaceChildren(...lanes.filter(l => l.more).map(pipeCard));
  }

  // ------------------------------------------------------------------ runs
  function runRow(r) {
    const res = r.result;
    const rr = el('div', 'rr');
    if (res && (res.link || res.summary || res.credits != null)) {
      if (res.link) rr.append(el('a', { class: 'dl', href: res.link, target: '_blank', rel: 'noopener' }, svg(I.drive), `Open ${res.batch || 'the batch'} in Drive`));
      else if (res.batch) rr.append(el('b', null, res.batch));
      if (res.summary) rr.append(el('p', null, res.summary));
      if (res.credits != null) rr.append(el('span', 'cr', `${F(res.credits)} credits used`));
    } else if (r.note) rr.append(el('span', null, r.note));
    else rr.append(el('span', 'na', ({ queued: 'Waiting to be picked up (within the hour)', running: r.startedAt ? `Started ${ago(r.startedAt)}` : 'Working on it', cancelled: 'Cancelled before it started', skipped: 'Skipped' })[r.status] || '–'));
    const ra = el('div', 'ra');
    if (r.sessionId) ra.append(el('a', { href: 'https://claude.ai/code/' + r.sessionId, target: '_blank', rel: 'noopener', title: 'Open the Claude session' }, 'Session', svg(I.ext)));
    if (r.status === 'queued' && canReq()) ra.append(el('button', { type: 'button', class: 'btn sm', onclick: e => cancel(r, e.currentTarget) }, 'Cancel'));
    return el('div', 'run',
      el('div', 'rs', el('span', { class: 'pill ' + r.status }, STATUS[r.status] || r.status)),
      r.lane === 'daily'
        ? el('div', 'rqw', el('span', 'rp', 'Daily batch'), el('span', 'rq', r.scheduled ? 'Started by the schedule' : 'Started by hand from this page'))
        : el('div', 'rqw', el('span', 'rp', r.laneName), r.request ? el('span', 'rq', r.request) : null,
          r.understood && r.understood !== r.request ? el('span', 'ru', r.understood) : null),
      el('div', 'rw', when(r.createdAt), el('small', null, [ago(r.createdAt), r.cap != null && r.lane !== 'review' ? `cap ${F(r.cap)}` : null].filter(Boolean).join(' · '))),
      rr, ra);
  }
  async function cancel(r, btn) {
    btn.disabled = true;
    try { await api(`/api/runs/${encodeURIComponent(r.id)}/cancel`, {}); toast('Cancelled. It won\'t start.'); await load(); }
    catch (err) { toast(err.message); btn.disabled = false; }
  }
  function renderRuns() {
    const f = state.filter, list = state.d.runs.filter(r => f === 'all' || (f === 'daily' ? r.lane === 'daily' : r.lane !== 'daily'));
    $('runList').replaceChildren(...(list.length ? list.slice(0, 40).map(runRow)
      : [el('div', 'empty', el('b', null, f === 'daily' ? 'No daily runs yet.' : 'No runs yet.'), admin() ? 'Requests you send show up here within seconds.' : 'Requests the team sends show up here.')]));
  }
  for (const b of $('runFilter').querySelectorAll('button')) b.addEventListener('click', () => {
    state.filter = b.dataset.f;
    for (const x of $('runFilter').querySelectorAll('button')) x.setAttribute('aria-pressed', String(x === b));
    renderRuns();
  });

  // ------------------------------------------------------------------ credits and limits
  const CAPS = [['winners', 'Winner versions'], ['ideas', 'New ideas'], ['newproduct', 'New products (each)'], ['statics', 'Statics only'], ['daily', 'Daily batch']];
  function renderCredits() {
    const d = state.d, s = S(), b = d.balance;
    $('balBig').textContent = b ? F(Math.round(b.credits)) : '–';
    $('balSub').textContent = b ? `Checked ${day(b.at)} (${ago(b.at)}). The dispatcher records it every hour.` : 'The dispatcher records the balance every hour; it shows here after its first check.';
    const pct = s.weekCeiling ? Math.min(100, d.week.reserved / s.weekCeiling * 100) : 0;
    $('weekTxt').textContent = `${F(Math.round(d.week.reserved))} of ${F(s.weekCeiling)}`;
    const wk = d.runs.filter(r => r.createdAt >= Date.now() - 7 * 864e5);
    const done = wk.filter(r => r.result && r.result.credits != null);
    const used = done.reduce((a, r) => a + r.result.credits, 0);
    const open = wk.filter(r => r.status === 'queued' || r.status === 'running' || r.status === 'needs_attention');
    $('balUse').replaceChildren(
      el('dt', null, 'Used by finished runs, 7 days'), el('dd', 'tab', `${F(Math.round(used * 10) / 10)} credits`),
      el('dt', null, 'Finished runs, 7 days'), el('dd', 'tab', String(done.length)),
      el('dt', null, 'Still open (up to their caps)'), el('dd', 'tab', `${open.length} · ${F(open.reduce((a, r) => a + (r.cap || 0), 0))} credits`));
    $('weekBar').style.width = pct + '%'; $('weekBar').classList.toggle('hi', pct >= 90);
    $('trackerLink').href = d.links.tracker;
    const ro = !canReq();
    if (!state.limitsDirty && !document.activeElement?.closest?.('#limitsForm')) {
      $('capGrid').replaceChildren(...CAPS.map(([k, label]) => el('label', null, label, el('input', { id: 'cap_' + k, type: 'number', inputmode: 'numeric', min: 0, step: 5, value: s.caps[k], disabled: ro }))));
      $('weekCeiling').value = s.weekCeiling; $('balanceFloor').value = s.balanceFloor;
      if (admin()) { $('branch').value = s.branch || ''; $('envId').value = s.envId || ''; $('permMode').value = s.permMode || 'auto'; }
      if (admin()) $('storeBase').textContent = d.storage && d.storage.kind ? (d.storage.base || `${d.storage.kind} (its address shows after the first save)`) : 'not connected';
    }
    for (const id of ['weekCeiling', 'balanceFloor', 'branch', 'envId', 'permMode']) $(id).disabled = ro;
  }
  $('limitsForm').addEventListener('input', () => { state.limitsDirty = true; });
  $('limitsForm').addEventListener('submit', async e => {
    e.preventDefault();
    if (!canReq()) return;
    const m = $('limitsMsg'), caps = {};
    for (const [k] of CAPS) caps[k] = Number($('cap_' + k).value);
    m.className = 'msg'; m.textContent = 'Saving…';
    try {
      const r = await api('/api/settings', { caps, weekCeiling: Number($('weekCeiling').value), balanceFloor: Number($('balanceFloor').value), branch: $('branch').value, envId: $('envId').value, permMode: $('permMode').value });
      state.d.settings = { ...state.d.settings, ...r.settings }; state.limitsDirty = false;
      m.className = 'msg ok'; m.textContent = 'Saved.';
      $('pipes').dataset.key = ''; render();
    } catch (err) { m.className = 'msg err'; m.textContent = err.message; }
  });

  load();
  setInterval(() => { if (!document.hidden) load(); }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) load(); });
})();
