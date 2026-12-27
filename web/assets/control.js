// Pipelines page. Everything it shows comes from GET /api/control (the queue + the agents' status file); the team login
// queues runs (POST /api/runs), cancels queued ones (POST /api/runs/<id>/cancel) and saves settings (POST /api/settings).
// No AI runs in the page: a request is queued and a Claude session picks it up within the hour.
// The client login gets no credits or limits from the server, and the page shows none.
(() => {
  const $ = id => document.getElementById(id), root = document.documentElement;
  const state = { d: null, filter: 'all', drafts: {}, busy: false, dirty: {} };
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
      if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v;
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
    cal: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    coin: '<circle cx="12" cy="12" r="9"/><path d="M14.8 9.2A3 3 0 0 0 12 8c-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2a3 3 0 0 1-2.8-1.2M12 6.5v1.5M12 16v1.5"/>',
    lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    drive: '<path d="M8 3h8l6 11-4 7H6l-4-7z"/><path d="M8 3l6 11H2M16 3l-6 11 4 7"/>',
    ext: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    warn: '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
    send: '<path d="M4 12h15M13 6l6 6-6 6"/>',
    check: '<path d="m5 12 5 5 9-10"/>',
  };
  const ACC = { winners: 'var(--s)', ideas: 'var(--v)', newproduct: 'var(--good)', statics: '#8b5cf6', review: 'var(--ink3)', daily: 'var(--s)' };
  const STATUS = { queued: 'Queued', running: 'Running', done: 'Finished', failed: 'Failed', needs_attention: 'Needs attention', cancelled: 'Cancelled', skipped: 'Skipped' };

  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const hm = d => d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  function when(ms) {
    if (!ms) return '';
    const d = new Date(ms), n = new Date(), y = new Date(n); y.setDate(n.getDate() - 1);
    if (d.toDateString() === n.toDateString()) return 'Today, ' + hm(d);
    if (d.toDateString() === y.toDateString()) return 'Yesterday, ' + hm(d);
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
  // a UTC date (YYYY-MM-DD) as "today", "tomorrow" or "Tue, Dec 29"
  function dateLabel(iso) {
    if (!iso) return '';
    const [y, m, dd] = iso.split('-').map(Number), d = new Date(Date.UTC(y, m - 1, dd));
    const today = new Date().toISOString().slice(0, 10), tom = new Date(Date.now() + 864e5).toISOString().slice(0, 10);
    if (iso === today) return 'today';
    if (iso === tom) return 'tomorrow';
    return `${WD[d.getUTCDay()]}, ${MON[d.getUTCMonth()]} ${d.getUTCDate()}`;
  }
  const sydney = ms => new Date(ms).toLocaleTimeString('en-AU', { timeZone: 'Australia/Sydney', hour: 'numeric', minute: '2-digit' }).replace(' ', '\u00a0');
  const plural = (n, one, many = one + 's') => `${n} ${n === 1 ? one : many}`;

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
  const capText = lane => admin() && S().caps ? (lane === 'review' ? 'Spends no credits' : `Up to ${F(S().caps[lane] ?? 0)} credits`) : null;

  function render() {
    document.body.classList.toggle('admin', admin());
    if (!admin()) $('credits')?.remove();                 // the client view has no credits or limits at all
    renderWho(); renderNotices(); renderFacts(); renderDaily(); renderIdeas(); renderPipes(); renderRuns();
    if (admin()) renderCredits();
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
    if (!d.requests.on && admin()) {
      n.push(note('warn', 'Requests are off.', d.requests.why === 'no-admin'
        ? 'No team login is set up for this site yet, so nobody can send requests from here. The schedules and the runs below still show.'
        : 'The run queue is not connected yet, so requests can\'t be sent from here. The schedules and the runs below still show.'));
    } else if (!admin()) {
      n.push(note('info', 'You are seeing the client view.', 'The pipelines run on their schedules and the Libra Cases team sends the requests; every run and its result shows up here.'));
    }
    if (!d.status.ok && d.status.why !== 'not-set-up') n.push(note('warn', 'Run updates are late.', 'The latest status of the runs could not be read just now; it refreshes every minute.'));
    $('notices').replaceChildren(...n);
  }

  function renderFacts() {
    const d = state.d, s = S(), dv = d.delivered, ideas = d.ideas;
    const deliv = dv.ads != null
      ? [F(dv.ads), 'Ads delivered in the last 7 days', `From ${plural(dv.runs, 'finished run')}, all in Drive and the ad tracker`]
      : dv.batches
        ? [String(dv.batches), dv.batches === 1 ? 'Batch delivered in the last 7 days' : 'Batches delivered in the last 7 days', 'Each one a folder of finished ads in Drive']
        : ['–', 'Ads delivered in the last 7 days', 'Shows as soon as the first run finishes'];
    $('facts').replaceChildren(
      el('div', null, el('strong', 'tab', deliv[0]), el('span', null, deliv[1]), el('small', null, deliv[2])),
      el('div', null, el('strong', null, el('i', { class: s.daily.enabled ? 'on' : 'off', 'aria-hidden': 'true' }), s.daily.enabled ? 'Every day' : 'Off'), el('span', null, 'Daily winning ads'),
        el('small', null, s.daily.enabled ? `Next run ${day(d.daily.nextAt)} · ${plural(s.daily.winners, 'winner')} × ${s.daily.versions} versions` : 'Turned off: no daily runs until the team turns them on')),
      el('div', null, el('strong', null, el('i', { class: ideas.enabled ? 'on' : 'off', 'aria-hidden': 'true' }), ideas.enabled ? `Every ${ideas.everyDays} days` : 'Off'), el('span', null, 'New ideas'),
        el('small', null, ideas.enabled ? `Next run ${dateLabel(ideas.nextDate)} · ${ideas.product}` : 'Turned off: no new ideas runs until the team turns them on')),
    );
  }

  // ------------------------------------------------------------------ steppers (both schedules)
  for (const b of document.querySelectorAll('.num button')) b.addEventListener('click', () => {
    const inp = b.parentElement.querySelector('input'), step = Number(b.dataset.step);
    inp.value = Math.min(Number(inp.max), Math.max(Number(inp.min), (Number(inp.value) || 0) + step));
    inp.closest('form').dispatchEvent(new Event('input'));
  });
  const ro = form => { for (const x of form.querySelectorAll('input, button:not([type=submit]):not(#dailyNow):not(#ideasNow)')) x.disabled = !canReq(); };
  const busyForm = id => state.dirty[id] || document.activeElement?.closest?.('#' + id);

  // ------------------------------------------------------------------ 1. daily winning ads
  function dailyValues() {
    const v = k => Number($('d_' + k).value);
    return { enabled: $('d_enabled').checked, winners: v('winners'), versions: v('versions'), statics: v('statics'), cap: v('cap') };
  }
  function dailySummary() {
    const v = dailyValues();
    $('dailySum').replaceChildren('Each run: ', el('b', null, `${plural(v.winners, 'winning video')} × ${v.versions} versions`), ` = ${v.winners * v.versions} videos, plus `,
      el('b', null, plural(v.statics, 'poster static')), admin() ? `, up to ${F(v.cap)} credits a day.` : '.');
    $('d_enabled_t').textContent = v.enabled ? 'On' : 'Off';
  }
  function renderDaily() {
    const d = state.d, s = S();
    $('dailyState').textContent = s.daily.enabled ? 'On' : 'Off';
    $('dailyState').className = 'state' + (s.daily.enabled ? '' : ' off');
    const local = hm(new Date(d.daily.nextAt)), mine = Intl.DateTimeFormat().resolvedOptions().timeZone;
    $('dailyWhen').replaceChildren(svg(I.clock), 'Every day at ', el('b', null, '18:13 UTC'), ` · ${sydney(d.daily.nextAt)} in Sydney`,
      mine && !/^(UTC|Etc\/UTC|Australia\/(Sydney|Melbourne|Canberra|ACT|NSW|Victoria))$/.test(mine) ? ` · ${local} your time` : '',
      s.daily.enabled ? ` · next run ${ago(d.daily.nextAt)}` : ' · turned off');
    ro($('dailyForm'));
    if (!busyForm('dailyForm')) {
      $('d_enabled').checked = s.daily.enabled;
      for (const k of ['winners', 'versions', 'statics']) $('d_' + k).value = s.daily[k];
      if (s.caps) $('d_cap').value = s.caps.daily;
    }
    dailySummary();
    const daily = d.runs.filter(r => r.lane === 'daily');
    $('dailyRuns').replaceChildren(...(daily.length ? daily.slice(0, 5).map(runRow)
      : [el('div', 'empty', el('b', null, 'No daily runs yet.'), s.daily.enabled ? `The first one starts ${ago(d.daily.nextAt)}${admin() ? ', or press Run one now' : ''}.` : 'Daily winning ads are off.')]));
  }
  $('dailyForm').addEventListener('input', () => { state.dirty.dailyForm = true; dailySummary(); });
  $('dailyForm').addEventListener('submit', async e => {
    e.preventDefault();
    if (!canReq()) return;
    const v = dailyValues(), m = $('dailyMsg');
    m.className = 'msg'; m.textContent = 'Saving…';
    try {
      const r = await api('/api/settings', { daily: { enabled: v.enabled, winners: v.winners, versions: v.versions, statics: v.statics }, caps: { daily: v.cap } });
      state.d.settings = r.settings; state.dirty.dailyForm = false;
      m.className = 'msg ok'; m.textContent = 'Saved. The next daily run uses these.';
      await load();
    } catch (err) { m.className = 'msg err'; m.textContent = err.message; }
  });
  $('dailyNow').addEventListener('click', () => runNow('dailyNow', 'dailyMsg', { lane: 'daily' }));

  async function runNow(btnId, msgId, body) {
    if (!canReq()) return;
    const m = $(msgId), b = $(btnId); b.disabled = true; m.className = 'msg'; m.textContent = 'Adding to the queue…';
    try { await queue(body); m.className = 'msg ok'; m.textContent = 'Queued: it starts within the hour.'; }
    catch (err) {
      m.className = 'msg err'; m.textContent = err.message;
      if (err.info && err.info.canOverride) m.append(' ', el('button', { type: 'button', class: 'btn sm', onclick: () => runNow(btnId, msgId, { ...body, override: true }) }, 'Run it anyway'));
    } finally { b.disabled = false; }
  }

  // ------------------------------------------------------------------ 2. new ideas: the schedule
  function ideasValues() {
    return {
      enabled: $('i_enabled').checked,
      everyDays: Number($('i_every').querySelector('[aria-pressed=true]')?.dataset.v || 3),
      products: ideasOrder([...$('i_products').querySelectorAll('[aria-pressed=true]')].map(b => b.dataset.v)),
      projects: Number($('i_projects').value), statics: Number($('i_statics').value), cap: Number($('i_cap').value),
    };
  }
  // the rotation keeps its order: the bags already in it stay where they are, new ones join at the end
  const ideasOrder = picked => [...S().ideas.products.filter(p => picked.includes(p)), ...picked.filter(p => !S().ideas.products.includes(p))];
  function ideasSummary() {
    const v = ideasValues();
    $('i_enabled_t').textContent = v.enabled ? 'On' : 'Off';
    $('ideasSum').replaceChildren('Each run: ', el('b', null, `${plural(v.projects, 'video project')} (${v.projects * 4} videos)`), ' + ', el('b', null, plural(v.statics, 'static')),
      ` for the next bag in turn, every ${v.everyDays} days`, admin() ? `, up to ${F(v.cap)} credits a run.` : '.',
      v.products.length ? '' : el('span', 'warnx', ' Pick at least one bag.'));
    $('ideasSave').disabled = !v.products.length;
  }
  function renderIdeas() {
    const d = state.d, s = S(), sch = d.ideas;
    $('ideasState').textContent = sch.enabled ? `Every ${sch.everyDays} days` : 'Off';
    $('ideasState').className = 'state' + (sch.enabled ? '' : ' off');
    $('ideasWhen').replaceChildren(svg(I.cal), ...(sch.enabled
      ? ['Next run ', el('b', null, dateLabel(sch.nextDate)), ' for the ', el('b', null, sch.product), sch.last ? ` · last run ${dateLabel(sch.last)}` : ' · no run yet']
      : ['Turned off: no automatic New ideas runs']));
    if (!busyForm('ideasForm')) {
      $('i_enabled').checked = s.ideas.enabled;
      for (const b of $('i_every').querySelectorAll('button')) b.setAttribute('aria-pressed', String(Number(b.dataset.v) === s.ideas.everyDays));
      $('i_products').replaceChildren(...d.products.filter(p => canReq() || s.ideas.products.includes(p)).map(p => el('button', { type: 'button', class: 'bag', 'data-v': p, 'aria-pressed': String(s.ideas.products.includes(p)),
        onclick: e => { const x = e.currentTarget; x.setAttribute('aria-pressed', String(x.getAttribute('aria-pressed') !== 'true')); $('ideasForm').dispatchEvent(new Event('input')); } },
        svg(I.check), p)));
      $('i_projects').value = s.ideas.projects; $('i_statics').value = s.ideas.statics;
      if (s.caps) $('i_cap').value = s.caps.ideas;
    }
    ro($('ideasForm'));
    ideasSummary();
    $('ideasTurns').replaceChildren(...s.ideas.products.map(p => el('li', { class: sch.enabled && p === sch.product ? 'next' : null },
      el('span', null, p), sch.enabled && p === sch.product ? el('em', null, 'next') : null)));
    const list = d.runs.filter(r => r.lane === 'ideas');
    $('ideasRuns').replaceChildren(...(list.length ? list.slice(0, 5).map(runRow)
      : [el('div', 'empty', el('b', null, 'No New ideas runs yet.'), sch.enabled ? `The first one starts ${dateLabel(sch.nextDate)}, for the ${sch.product}.` : 'The New ideas schedule is off.')]));
  }
  for (const b of $('i_every').querySelectorAll('button')) b.addEventListener('click', () => {
    if (!canReq()) return;
    for (const x of $('i_every').querySelectorAll('button')) x.setAttribute('aria-pressed', String(x === b));
    $('ideasForm').dispatchEvent(new Event('input'));
  });
  $('ideasForm').addEventListener('input', () => { state.dirty.ideasForm = true; ideasSummary(); });
  $('ideasForm').addEventListener('submit', async e => {
    e.preventDefault();
    if (!canReq()) return;
    const v = ideasValues(), m = $('ideasMsg');
    if (!v.products.length) { m.className = 'msg err'; m.textContent = 'Pick at least one bag.'; return; }
    m.className = 'msg'; m.textContent = 'Saving…';
    try {
      const r = await api('/api/settings', { ideas: { enabled: v.enabled, everyDays: v.everyDays, products: v.products, projects: v.projects, statics: v.statics }, caps: { ideas: v.cap } });
      state.d.settings = r.settings; state.dirty.ideasForm = false;
      m.className = 'msg ok'; m.textContent = 'Saved. The next New ideas run uses these.';
      await load();
    } catch (err) { m.className = 'msg err'; m.textContent = err.message; }
  });
  $('ideasNow').addEventListener('click', () => runNow('ideasNow', 'ideasMsg', { lane: 'ideas', auto: true }));

  // ------------------------------------------------------------------ request boxes
  function draft(lane) { return (state.drafts[lane] ||= { fields: {}, text: '' }); }
  function fieldInput(lane, f, id) {
    const dv = draft(lane).fields[f.key];
    const common = { id, name: f.key };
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
  const head = l => el('div', 'ph', el('span', 'pi', svg(I[l.id])), el('div', null, el('h3', null, l.name), el('p', 'tl', l.tagline || '')));
  const about = l => [el('p', 'bl', l.blurb), el('ul', 'pts', ...(l.points || []).map(p => el('li', null, p)))];
  const asks = l => [el('span', 'exh', 'What people ask it'), el('ul', 'exq', ...l.examples.map(x => el('li', null, x.text)))];
  // Without the right to send (the client login, or requests off): what the pipeline does and what people ask it.
  function showCard(l, wide) {
    const foot = el('div', 'pfoot', capText(l.id) ? el('span', 'cap', svg(I.coin), capText(l.id)) : el('span'), el('span', 'lock', svg(I.lock), 'Sent by the team'));
    const card = el('div', { class: 'card pipe off' + (wide ? ' wide' : ''), style: `--acc:${ACC[l.id]}`, 'data-lane': l.id });
    if (wide) card.append(el('div', 'pcol', head(l), ...about(l)), el('div', 'pcol', ...asks(l), foot));
    else card.append(head(l), ...about(l), ...asks(l), foot);
    return card;
  }
  function pipeCard(l, wide) {
    if (!canReq()) return showCard(l, wide);
    const card = el('form', { class: 'card pipe' + (wide ? ' wide' : ''), style: `--acc:${ACC[l.id]}`, novalidate: true, 'data-lane': l.id });
    const fields = el('div', 'pf' + (wide ? ' four' : ''));
    for (const f of l.fields) {
      const id = `f_${l.id}_${f.key}`;
      fields.append(el('label', { for: id, class: f.kind === 'text' && l.fields.length === 1 ? 'full' : null }, el('span', null, f.label), fieldInput(l.id, f, id), f.hint ? el('small', null, f.hint) : null));
    }
    const ta = el('textarea', { id: `t_${l.id}`, name: 'request', rows: 3, maxlength: 2000, placeholder: l.textPlaceholder || '' });
    ta.value = draft(l.id).text || '';
    fields.append(el('label', { for: ta.id, class: 'full' }, el('span', null, l.textLabel || 'Request'), ta));
    const ex = el('div', 'ex', el('span', null, 'Examples'), el('div', null, ...l.examples.map(x => el('button', { type: 'button', class: 'chip', onclick: () => fill(card, l, x) }, x.text))));
    const msg = el('div', { class: 'pmsg', hidden: true, role: 'status' });
    const foot = el('div', 'pfoot', el('span', 'cap', svg(I.coin), capText(l.id)), el('button', { class: 'btn primary', type: 'submit' }, 'Send request', svg(I.send)));
    if (wide) card.append(el('div', 'pcol', head(l), ...about(l), ex), el('div', 'pcol', fields, msg, foot));
    else card.append(head(l), ...about(l), fields, ex, msg, foot);
    card.addEventListener('input', () => { const dr = draft(l.id); dr.text = ta.value; for (const f of l.fields) dr.fields[f.key] = card.elements[f.key].value; saveDrafts(); });
    card.addEventListener('submit', e => { e.preventDefault(); submitPipe(card, l, false); });
    return card;
  }
  function fill(card, l, x) {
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
    const lanes = state.d.lanes;
    const key = JSON.stringify([canReq(), admin(), lanes.map(l => l.id), S().caps || null]);   // keep what is being typed
    if ($('pipesMore').dataset.key === key) return;
    $('pipesMore').dataset.key = key;
    $('ideasAsk').replaceChildren(...lanes.filter(l => l.place === 'ideas').map(l => pipeCard(l, true)));
    $('productsAsk').replaceChildren(...lanes.filter(l => l.place === 'products').map(l => pipeCard(l, true)));
    $('pipesMore').replaceChildren(...lanes.filter(l => l.more).map(l => pipeCard(l, false)));
  }

  // ------------------------------------------------------------------ runs
  function label(r) {
    if (r.lane === 'daily') return ['Daily winning ads', r.scheduled ? 'Started by the schedule' : 'Started by hand from this page'];
    if (r.lane === 'ideas' && (r.scheduled || r.auto)) return ['New ideas · automatic', [r.product, r.scheduled ? 'started by the schedule' : 'started by hand from this page'].filter(Boolean).join(' · ')];
    if (r.lane === 'ideas') return ['New ideas · on request', r.request];
    return [r.laneName, r.request];
  }
  function runRow(r) {
    const res = r.result;
    const rr = el('div', 'rr');
    if (res && (res.link || res.summary || res.ads != null || res.credits != null)) {
      if (res.link) rr.append(el('a', { class: 'dl', href: res.link, target: '_blank', rel: 'noopener' }, svg(I.drive), `Open ${res.batch || 'the batch'} in Drive`));
      else if (res.batch) rr.append(el('b', null, res.batch));
      if (res.ads != null) rr.append(el('span', 'ads', plural(res.ads, 'ad')));
      if (res.summary) rr.append(el('p', null, res.summary));
      if (res.credits != null) rr.append(el('span', 'cr', `${F(res.credits)} credits used`));
    } else if (r.note) rr.append(el('span', null, r.note));
    else rr.append(el('span', 'na', ({ queued: 'Waiting to be picked up (within the hour)', running: r.startedAt ? `Started ${ago(r.startedAt)}` : 'Working on it', cancelled: 'Cancelled before it started', skipped: 'Skipped' })[r.status] || '–'));
    const ra = el('div', 'ra');
    if (r.sessionId) ra.append(el('a', { href: 'https://claude.ai/code/' + r.sessionId, target: '_blank', rel: 'noopener', title: 'Open the Claude session' }, 'Session', svg(I.ext)));
    if (r.status === 'queued' && canReq()) ra.append(el('button', { type: 'button', class: 'btn sm', onclick: e => cancel(r, e.currentTarget) }, 'Cancel'));
    const [title, sub] = label(r);
    const generic = !(r.lane === 'daily' || (r.lane === 'ideas' && (r.scheduled || r.auto)));
    return el('div', 'run',
      el('div', 'rs', el('span', { class: 'pill ' + r.status }, STATUS[r.status] || r.status)),
      el('div', 'rqw', el('span', 'rp', title), sub ? el('span', 'rq', sub) : null,
        generic && r.understood && r.understood !== r.request ? el('span', 'ru', r.understood) : null),
      el('div', 'rw', when(r.createdAt), el('small', null, [ago(r.createdAt), r.cap != null && r.lane !== 'review' ? `cap ${F(r.cap)}` : null].filter(Boolean).join(' · '))),
      rr, ra);
  }
  async function cancel(r, btn) {
    btn.disabled = true;
    try { await api(`/api/runs/${encodeURIComponent(r.id)}/cancel`, {}); toast('Cancelled. It won\'t start.'); await load(); }
    catch (err) { toast(err.message); btn.disabled = false; }
  }
  function renderRuns() {
    const f = state.filter;
    const list = state.d.runs.filter(r => f === 'all' || (f === 'daily' ? r.lane === 'daily' : f === 'ideas' ? r.lane === 'ideas' : r.lane !== 'daily' && r.lane !== 'ideas'));
    $('runList').replaceChildren(...(list.length ? list.slice(0, 40).map(runRow)
      : [el('div', 'empty', el('b', null, 'No runs here yet.'), 'The daily winning ads and New ideas runs show up here as they start, and so does every request.')]));
  }
  for (const b of $('runFilter').querySelectorAll('button')) b.addEventListener('click', () => {
    state.filter = b.dataset.f;
    for (const x of $('runFilter').querySelectorAll('button')) x.setAttribute('aria-pressed', String(x === b));
    renderRuns();
  });

  // ------------------------------------------------------------------ 6. credits and limits (team login only)
  const CAPS = [['winners', 'Winner versions'], ['ideas', 'New ideas (a run)'], ['newproduct', 'New products (each)'], ['statics', 'Statics only'], ['daily', 'Daily winning ads']];
  function renderCredits() {
    const d = state.d, s = S(), b = d.balance;
    $('balBig').textContent = b ? F(Math.round(b.credits)) : '–';
    $('balSub').textContent = b ? `Checked ${day(b.at)} (${ago(b.at)}). The dispatcher records it every hour.` : 'The dispatcher records the balance every hour; it shows here after its first check.';
    const pct = s.weekCeiling ? Math.min(100, d.week.reserved / s.weekCeiling * 100) : 0;
    $('weekTxt').textContent = `${F(Math.round(d.week.reserved))} of ${F(s.weekCeiling)}`;
    $('weekBar').style.width = pct + '%'; $('weekBar').classList.toggle('hi', pct >= 90);
    const wk = d.runs.filter(r => r.createdAt >= Date.now() - 7 * 864e5);
    const done = wk.filter(r => r.result && r.result.credits != null);
    const open = wk.filter(r => ['queued', 'running', 'needs_attention'].includes(r.status));
    $('balUse').replaceChildren(
      el('dt', null, 'Used by finished runs, 7 days'), el('dd', 'tab', `${F(Math.round(done.reduce((a, r) => a + r.result.credits, 0) * 10) / 10)} credits`),
      el('dt', null, 'Finished runs, 7 days'), el('dd', 'tab', String(done.length)),
      el('dt', null, 'Still open (up to their caps)'), el('dd', 'tab', `${open.length} · ${F(open.reduce((a, r) => a + (r.cap || 0), 0))} credits`));
    $('trackerLink').href = d.links.tracker;
    const off = !canReq();
    if (!busyForm('limitsForm')) {
      $('capGrid').replaceChildren(...CAPS.map(([k, lab]) => el('label', null, lab, el('input', { id: 'cap_' + k, type: 'number', inputmode: 'numeric', min: 0, step: 5, value: s.caps[k], disabled: off }))));
      $('weekCeiling').value = s.weekCeiling; $('balanceFloor').value = s.balanceFloor;
      $('branch').value = s.branch || ''; $('envId').value = s.envId || ''; $('permMode').value = s.permMode || 'auto';
      $('storeBase').textContent = d.storage && d.storage.kind ? (d.storage.base || `${d.storage.kind} (its address shows after the first save)`) : 'not connected';
    }
    for (const id of ['weekCeiling', 'balanceFloor', 'branch', 'envId', 'permMode']) $(id).disabled = off;
    $('limitsForm').querySelector('button[type=submit]').disabled = off;
  }
  $('limitsForm').addEventListener('input', () => { state.dirty.limitsForm = true; });
  $('limitsForm').addEventListener('submit', async e => {
    e.preventDefault();
    if (!canReq()) return;
    const m = $('limitsMsg'), caps = {};
    for (const [k] of CAPS) caps[k] = Number($('cap_' + k).value);
    m.className = 'msg'; m.textContent = 'Saving…';
    try {
      const r = await api('/api/settings', { caps, weekCeiling: Number($('weekCeiling').value), balanceFloor: Number($('balanceFloor').value), branch: $('branch').value, envId: $('envId').value, permMode: $('permMode').value });
      state.d.settings = r.settings; state.dirty.limitsForm = false; state.dirty.dailyForm = state.dirty.ideasForm = false;
      m.className = 'msg ok'; m.textContent = 'Saved.';
      $('pipesMore').dataset.key = ''; await load();
    } catch (err) { m.className = 'msg err'; m.textContent = err.message; }
  });

  load();
  setInterval(() => { if (!document.hidden) load(); }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) load(); });
})();
