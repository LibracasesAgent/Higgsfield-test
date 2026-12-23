// The pipelines (lanes), their request fields, the default settings and the prompt each queued run gets.
// The wording of the prompt is the Libra Ads Control artifact's buildPrompt, with the fields typed into the form in place
// of its chat, and the result recorded with pipeline/control_sync.py instead of the artifact's database.
export const RUNBOOK = 'docs/RUNBOOKS.md';
export const DAILY_UTC = { hour: 18, minute: 13 };
export const DAILY_TIME = 'every day at 18:13 UTC (5:13 am Sydney)';
export const TRACKER_URL = 'https://docs.google.com/spreadsheets/d/1jznf-Vq_AFWulDGjHFhVZUFuK6iF8qLHsvD6g-WGX7c/edit';

export const PRODUCTS = ['Hobo Bag', 'Hobo 2.0', 'Vintage Bag', '3-Piece Set', 'Slouchy Bag', 'Silhouette Bag',
  '2-in-1 Convertible Backpack', 'Medium Hobo Crossbody Bag', 'PU Leather Tote Bag', 'Sling Bag'];
export const NEW_PRODUCT_FOLDERS = ['Silhouette Bag', '2-in-1 Convertible Backpack', 'Medium Hobo Crossbody Bag', 'PU Leather Tote Bag', 'Sling Bag'];

export const DEFAULTS = Object.freeze({
  daily: { enabled: true, winners: 1, versions: 8, statics: 4 },
  caps: { daily: 20, winners: 30, ideas: 250, newproduct: 150, statics: 40, review: 0 },
  weekCeiling: 1000,
  balanceFloor: 100,
  // what the dispatcher starts each run with (create_session)
  branch: 'claude/epic-cori-4jcsuw',
  envId: 'env_011WtzGv6wHh6gMshtbvXS4c',
  permMode: 'auto',
});
export const LIMITS = {
  'daily.winners': [1, 3], 'daily.versions': [4, 12], 'daily.statics': [0, 8],
  'caps.daily': [0, 500], 'caps.winners': [0, 1000], 'caps.ideas': [0, 2000], 'caps.newproduct': [0, 2000], 'caps.statics': [0, 1000],
  weekCeiling: [0, 20000], balanceFloor: [0, 20000],
};
export const PERM_MODES = ['auto', 'acceptEdits', 'default'];

// Field kinds: text (max length), int [min, max], select (options), week (a date).
export const LANES = [
  {
    id: 'daily', name: 'Daily batches', short: 'Daily', auto: true,
    blurb: 'Runs by itself every day: the ads winning right now, remade into new versions from the footage we already have. Nothing to type.',
    fields: [],
    run: (cap, f, s) => `Pipeline: DAILY BATCH. Follow ${RUNBOOK} section "Daily batch" step by step. Settings (from the control center: use these instead of reading the settings): winning videos ${s.daily.winners}, versions per winner ${s.daily.versions}, poster statics ${s.daily.statics}.`,
    understood: (f, s) => `${s.daily.winners} winning video(s) x ${s.daily.versions} versions + ${s.daily.statics} poster statics`,
  },
  {
    id: 'winners', name: 'Winning ad → versions', short: 'Winner versions',
    tagline: 'A winning ad, remade into versions to test',
    blurb: 'Name a winning ad, or let the numbers pick one. It comes back as a set of versions to test, each opening differently, with the creator\'s real voice.',
    points: ['8 versions by default', 'every version opens differently', 'own footage, real voice'],
    fields: [
      { key: 'winner', label: 'Winning ad', kind: 'text', max: 120, placeholder: 'e.g. 290-H5', hint: 'empty = this week\'s best' },
      { key: 'versions', label: 'Versions', kind: 'int', min: 4, max: 12, placeholder: '8', hint: '4 to 12' },
    ],
    textLabel: 'Anything else (optional)', textPlaceholder: 'e.g. keep the daughter story, try openings in the car',
    examples: [
      { text: '8 versions of 290-H5, the daughter one', fields: { winner: '290-H5', versions: 8 } },
      { text: 'Versions of our best video this week', fields: { winner: '', versions: 8 } },
      { text: '12 versions of 339-H5', fields: { winner: '339-H5', versions: 12 } },
    ],
    run: (cap, f) => `Pipeline: WINNING AD -> VERSIONS. Follow ${RUNBOOK} section "Winner versions" step by step.
Winner(s): ${f.winner || 'none named: the account\'s top winning video of the last 7 days, picked as the runbook says'}. Versions per winner: ${f.versions || 8}.`,
    understood: f => [f.winner ? `winner ${f.winner}` : 'winner: picked from the numbers', `${f.versions || 8} versions`].join('; '),
  },
  {
    id: 'ideas', name: 'New ideas', short: 'New ideas',
    tagline: 'A new angle, theme or format for a bag',
    blurb: 'Describe a new angle, theme or format. It becomes a batch built on a winning ad\'s framework, with human hooks and real footage first.',
    points: ['built on a winning ad', 'hooks that sound like a person', 'videos and/or statics'],
    fields: [
      { key: 'product', label: 'Bag', kind: 'select', options: PRODUCTS, empty: 'Any bag' },
      { key: 'theme', label: 'Theme', kind: 'text', max: 60, placeholder: 'e.g. New Year' },
      { key: 'videos', label: 'Videos', kind: 'int', min: 0, max: 5, placeholder: '0', hint: '4 hook versions each' },
      { key: 'statics', label: 'Statics', kind: 'int', min: 0, max: 20, placeholder: '0' },
    ],
    textLabel: 'The idea in words', textPlaceholder: 'e.g. A story where someone bumps into her in a crowd and her phone is still safe',
    needsText: true,
    examples: [
      { text: 'New Year batch for the Vintage Bag: 3 videos and 8 statics', fields: { product: 'Vintage Bag', theme: 'New Year', videos: 3, statics: 8 } },
      { text: 'Gift ideas for the Hobo 2.0, statics only', fields: { product: 'Hobo 2.0', theme: 'Gift', videos: 0, statics: 8 } },
      { text: 'A story where someone bumps into her in a crowd, Hobo Bag, 2 videos', fields: { product: 'Hobo Bag', theme: '', videos: 2, statics: 0 } },
    ],
    run: cap => `Pipeline: NEW IDEAS. Follow ${RUNBOOK} section "New ideas" step by step (CLAUDE.md section S and section 5; hooks from pipeline/data/hook_library.json and scene_openers.json first). The whole batch is capped at ${cap} credits.`,
    understood: f => {
      const counts = f.videos == null && f.statics == null ? 'no numbers given: the pipeline\'s defaults'
        : `${f.statics || 0} statics; ${f.videos || 0} video projects (4 hook versions each)`;
      return [f.product && `product ${f.product}`, f.theme && `theme "${f.theme}"`, counts].filter(Boolean).join('; ');
    },
  },
  {
    id: 'newproduct', name: 'New products', short: 'New products',
    tagline: 'Ads for a product from its Drive folder',
    blurb: 'Ads for a product from its folder in Drive New Products: its photos, clips and notes.',
    points: ['reads the Drive folder, not the website', 'no folder named = every untested folder'],
    fields: [
      { key: 'folder', label: 'Drive folder', kind: 'text', max: 120, placeholder: 'e.g. PU Leather Tote Bag', hint: 'empty = every folder with no ads yet', list: NEW_PRODUCT_FOLDERS },
    ],
    textLabel: 'Anything else (optional)', textPlaceholder: 'e.g. 2 videos and 6 statics',
    examples: [
      { text: 'New product ad sets for the PU Leather Tote Bag', fields: { folder: 'PU Leather Tote Bag' } },
      { text: 'New products', fields: { folder: '' } },
    ],
    run: (cap, f) => `Pipeline: NEW PRODUCTS. Follow ${RUNBOOK} section "New products" (CLAUDE.md section 2) for the folder named (none named: every folder whose tests are 0, one run each). Capped at ${cap} credits per product.
Folder: ${f.folder || 'none named'}.`,
    understood: f => f.folder ? `the Drive folder "${f.folder}"` : 'every New Products folder with no ads yet',
  },
  {
    id: 'statics', name: 'Statics only', short: 'Statics', more: true,
    tagline: 'Image ads and nothing else',
    blurb: 'Statics and nothing else. No videos, no voiceover, no presenter, no video clips.',
    points: ['0 videos, always', 'no voiceover or presenter'],
    fields: [
      { key: 'product', label: 'Bag', kind: 'select', options: PRODUCTS, empty: 'Any bag' },
      { key: 'theme', label: 'Theme', kind: 'text', max: 60, placeholder: 'e.g. Christmas' },
      { key: 'statics', label: 'Statics', kind: 'int', min: 1, max: 20, placeholder: '8' },
    ],
    textLabel: 'Anything else (optional)', textPlaceholder: 'e.g. gift tags and big numbers',
    examples: [
      { text: '8 Christmas statics for the Hobo 2.0', fields: { product: 'Hobo 2.0', theme: 'Christmas', statics: 8 } },
      { text: '4 statics for the 3-Piece Set, gift theme', fields: { product: '3-Piece Set', theme: 'Gift', statics: 4 } },
    ],
    run: () => `Pipeline: STATICS ONLY. Follow ${RUNBOOK} section "Statics only": plan with --statics N --projects 0 (N exactly as the request says) and render/upload with --only S. Make no video, no voiceover, no presenter, no AI video clip and no motion still. If plan lists any video, voiceover line or presenter item, stop and report it instead of running it.`,
    understood: f => [f.product && `product ${f.product}`, f.theme && `theme "${f.theme}"`, `${f.statics || 8} statics, 0 videos`].filter(Boolean).join('; '),
  },
  {
    id: 'review', name: 'Weekly review', short: 'Review', more: true,
    tagline: 'Last week\'s numbers into the rulebook',
    blurb: 'Last week\'s ad numbers into the report and the rulebook. Makes no ads and spends no credits.',
    points: ['no ads made', 'rulebook changes only when the request agrees'],
    fields: [
      { key: 'week', label: 'Week of (Monday)', kind: 'week' },
    ],
    textLabel: 'Decisions or notes (optional)', textPlaceholder: 'e.g. Julian: no more gift hooks',
    examples: [
      { text: 'Weekly review for last week', fields: { week: '' } },
      { text: 'Julian: no more gift hooks', fields: { week: '' } },
    ],
    run: () => `Pipeline: WEEKLY REVIEW (CLAUDE.md section W). Generate nothing in Higgsfield. Data: Meta insights through Higgsfield's Meta Ads read tools (read actions only), else the Ads Manager export the request names in Drive; else reply with exactly what is missing. Apply only the rulebook changes the request agrees with; commit them.`,
    understood: f => f.week ? `the week of ${f.week}` : 'last week',
  },
];
export const laneOf = id => LANES.find(l => l.id === id);

// What the page needs to draw the lanes (no prompt text).
export const publicLanes = () => LANES.map(({ run, understood, ...l }) => l);

// ---------------------------------------------------------------- settings
const clampInt = (v, [lo, hi]) => {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.min(hi, Math.max(lo, n)) : undefined;
};

// The stored settings merged over the defaults, every value checked.
export function settingsOf(stored) {
  return mergeSettings(structuredClone(DEFAULTS), stored || {});
}

// Apply a (partial) change to settings; values out of range are clamped, unknown keys ignored.
export function mergeSettings(base, patch) {
  const s = structuredClone(base);
  const p = patch && typeof patch === 'object' ? patch : {};
  if (p.daily && typeof p.daily === 'object') {
    if ('enabled' in p.daily) s.daily.enabled = p.daily.enabled === true || p.daily.enabled === 'on';
    for (const k of ['winners', 'versions', 'statics']) {
      const v = k in p.daily ? clampInt(p.daily[k], LIMITS['daily.' + k]) : undefined;
      if (v !== undefined) s.daily[k] = v;
    }
  }
  if (p.caps && typeof p.caps === 'object') {
    for (const k of ['daily', 'winners', 'ideas', 'newproduct', 'statics']) {
      const v = k in p.caps ? clampInt(p.caps[k], LIMITS['caps.' + k]) : undefined;
      if (v !== undefined) s.caps[k] = v;
    }
    s.caps.review = 0;
  }
  for (const k of ['weekCeiling', 'balanceFloor']) {
    const v = k in p ? clampInt(p[k], LIMITS[k]) : undefined;
    if (v !== undefined) s[k] = v;
  }
  if (typeof p.branch === 'string' && /^[\w.\/-]{1,120}$/.test(p.branch.trim())) s.branch = p.branch.trim();
  if (typeof p.envId === 'string' && /^env_[A-Za-z0-9]{6,60}$/.test(p.envId.trim())) s.envId = p.envId.trim();
  if (PERM_MODES.includes(p.permMode)) s.permMode = p.permMode;
  if (typeof p.updatedAt === 'number') s.updatedAt = p.updatedAt;
  return s;
}

export const capOf = (s, lane) => lane === 'review' ? 0 : Number(s.caps?.[lane] ?? DEFAULTS.caps[lane]) || 0;

// ---------------------------------------------------------------- a request
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, '').replace(/\r\n?/g, '\n').trim().slice(0, max);

// The fields of a request for a lane, checked: unknown keys dropped, numbers clamped, empty values dropped.
export function fieldsOf(lane, input) {
  const l = laneOf(lane), out = {};
  if (!l) return out;
  const f = input && typeof input === 'object' ? input : {};
  for (const d of l.fields) {
    const v = f[d.key];
    if (v == null || v === '') continue;
    if (d.kind === 'int') { const n = clampInt(v, [d.min, d.max]); if (n !== undefined) out[d.key] = n; }
    else if (d.kind === 'select') { if (d.options.includes(v)) out[d.key] = v; }
    else if (d.kind === 'week') { if (/^\d{4}-\d{2}-\d{2}$/.test(String(v))) out[d.key] = String(v); }
    else { const t = clean(v, d.max || 120).replace(/\n/g, ' '); if (t) out[d.key] = t; }
  }
  return out;
}

export const requestText = v => clean(v, 2000);

// "r" + time + random: sortable, unguessable enough, safe in a path.
export const newRunId = (now = Date.now()) => 'r' + now.toString(36) + Math.random().toString(36).slice(2, 7);
export const validRunId = id => typeof id === 'string' && /^(r[a-z0-9]{8,16}|daily-\d{4}-\d{2}-\d{2})$/.test(id);

// The whole instruction a cloud session gets for this run.
export function buildPrompt({ id, lane, request, fields = {}, settings, now = Date.now() }) {
  const l = laneOf(lane);
  if (!l) throw new Error('unknown pipeline: ' + lane);
  const s = settingsOf(settings), cap = capOf(s, lane);
  const words = lane === 'daily' ? '(the daily batch, queued by hand from the control center)' : (request || '(no words typed: only the fields below)');
  return `Dashboard run: ${l.name} pipeline (started from the Libra Cases control center, libra-ads.vercel.app/control, on ${new Date(now).toISOString().slice(0, 10)}). Dashboard run id: ${id}.
Nobody is watching this session: follow CLAUDE.md (section 0 setup first) and ${RUNBOOK}, never ask follow-up questions, decide sensibly and reply once at the end.

The request, as typed:
${words}

Understood as: ${l.understood(fields, s)}.

${l.run(cap, fields, s)}

Hard limits for this run:
- Credit cap: ${lane === 'review' ? '0 credits: no Higgsfield generation at all.' : `${cap} credits for everything this run generates. Note the Higgsfield balance before you start; when the next step would pass the cap, stop that step and say so in the reply.`}
- Only the models CLAUDE.md and pipeline/ai_gen.py name; no presets, no Ads Studio.
- Never publish anywhere. Never delete or move Drive files.

Finish as ${RUNBOOK} section "Finish" says: upload, tracker, client dashboard refresh, commit and push. Then record the result on the control center (also when the run stopped early), instead of the artifact database in section "Record the result":
python3 pipeline/control_sync.py result ${id} --status done|failed|skipped --batch B0xx --link "<Drive folder link>" --summary "<one or two plain sentences: what was made, anything left out>" --credits <credits used>
The reply: batch id and Drive folder link, what was made, warnings and QA flags, credits before -> after.`;
}

export function runTitle(lane, request, fields) {
  const l = laneOf(lane);
  const what = request || (l ? l.understood(fields || {}, settingsOf()) : '');
  return `Dashboard · ${l ? l.name : lane} · ${what.replace(/\s+/g, ' ').slice(0, 60)}`;
}

// ---------------------------------------------------------------- the runs list
export const STATUSES = ['queued', 'running', 'done', 'failed', 'needs_attention', 'cancelled', 'skipped'];
const FINAL = new Set(['done', 'failed', 'skipped']);

// The queue index (what the site wrote) + the agents' status file (what the runs did) -> one list, newest first.
export function mergeRuns(queue, status) {
  const st = (status && status.runs && typeof status.runs === 'object') ? status.runs : {};
  const out = [], seen = new Set();
  for (const q of Array.isArray(queue) ? queue : []) {
    if (!q || !validRunId(q.id) || seen.has(q.id)) continue;
    seen.add(q.id);
    const a = st[q.id] || {};
    let s = STATUSES.includes(a.status) ? a.status : 'queued';
    if (q.cancelled && (s === 'queued')) s = 'cancelled';
    out.push(view({ ...q, ...pick(a), status: s, lane: q.lane, request: q.request, createdAt: q.createdAt }));
  }
  for (const [id, a] of Object.entries(st)) {                     // runs that were never queued here (the scheduled daily batch)
    if (seen.has(id) || !validRunId(id) || !a) continue;
    out.push(view({ id, lane: a.lane || (id.startsWith('daily-') ? 'daily' : 'winners'), request: a.request || '', cap: a.cap,
      createdAt: a.createdAt || a.startedAt || a.updatedAt || 0, scheduled: id.startsWith('daily-'), ...pick(a),
      status: STATUSES.includes(a.status) ? a.status : 'running' }));
  }
  return out.sort((x, y) => (y.createdAt || 0) - (x.createdAt || 0));
}
function pick(a) {
  const o = {};
  for (const k of ['sessionId', 'startedAt', 'finishedAt', 'updatedAt', 'note']) if (a[k] != null) o[k] = a[k];
  if (a.result && typeof a.result === 'object') o.result = a.result;
  return o;
}
function view(r) {
  const res = r.result || {};
  const link = typeof res.link === 'string' && /^https:\/\/(drive|docs)\.google\.com\//.test(res.link) ? res.link : null;
  return {
    id: r.id, lane: r.lane, laneName: laneOf(r.lane)?.name || r.lane, request: String(r.request || '').slice(0, 400),
    understood: r.understood ? String(r.understood).slice(0, 300) : undefined,
    cap: Number.isFinite(+r.cap) ? +r.cap : null, createdAt: +r.createdAt || 0, status: r.status, scheduled: !!r.scheduled,
    sessionId: typeof r.sessionId === 'string' && /^session_[A-Za-z0-9]+$/.test(r.sessionId) ? r.sessionId : null,
    startedAt: +r.startedAt || null, finishedAt: +r.finishedAt || null, note: r.note ? String(r.note).slice(0, 300) : undefined,
    result: FINAL.has(r.status) || r.result ? {
      batch: typeof res.batch === 'string' ? res.batch.slice(0, 20) : null, link,
      summary: typeof res.summary === 'string' ? res.summary.slice(0, 500) : null,
      credits: Number.isFinite(+res.credits) && res.credits !== null && res.credits !== '' ? +res.credits : null,
    } : null,
  };
}

// Credits reserved by runs of the last 7 days (their caps), as the artifact counted them.
export function reservedThisWeek(runs, now = Date.now()) {
  const since = now - 7 * 864e5;
  return runs.filter(r => (r.createdAt || 0) >= since && !['failed', 'cancelled', 'skipped'].includes(r.status))
    .reduce((s, r) => s + (r.result && r.result.credits != null ? r.result.credits : (Number(r.cap) || 0)), 0);
}

// The next scheduled daily run after `now` (epoch ms).
export function nextDaily(now = Date.now()) {
  const d = new Date(now);
  const t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), DAILY_UTC.hour, DAILY_UTC.minute);
  return t > now ? t : t + 864e5;
}
