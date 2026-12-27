// Demo runs for the local server and the screenshots ONLY (never deployed: dev/ is not in the deploy payload). They go
// through the real APIs and pipeline/control_sync.py --local, like real runs: queued requests, the schedules' own runs
// (daily-<date>, ideas-<date>, no queue entry), a balance. Production shows only what the agents really write.
import { readFile, writeFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const REPO = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const sync = (dir, ...a) => execFileSync('python3', [join(REPO, 'pipeline', 'control_sync.py'), '--local', dir, ...a], { encoding: 'utf8' });
const H = 3600e3;
const date = ms => new Date(ms).toISOString().slice(0, 10);

export async function seedDemo(base, dir, teamCookie) {
  const post = (path, body) => fetch(base + path, { method: 'POST', headers: { cookie: teamCookie, origin: base, 'content-type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());
  const now = Date.now();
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
  sync(dir, 'result', ids[0], '--status', 'done', '--batch', 'B067', '--link', 'https://drive.google.com/drive/folders/demo-B067', '--ads', '12', '--summary', '12 versions of 339-H5, each opening differently; the creator\'s voice kept.', '--credits', '0');
  sync(dir, 'set', ids[1], '--status', 'running', '--session', 'session_01DemoReview');
  sync(dir, 'result', ids[1], '--status', 'done', '--summary', 'Report written; two hook rules added to the rulebook. No ads made.', '--credits', '0');
  sync(dir, 'set', ids[2], '--status', 'needs_attention', '--session', 'session_01DemoStatics', '--note', 'Two of the 8 statics failed the word check; the other 6 are in Drive.');
  sync(dir, 'set', ids[3], '--status', 'running', '--session', 'session_01DemoIdeas');
  const days = [[20, 'B068', '8 new versions of 290-H5 (the daughter story) and 4 poster statics.', 12, 0], [44, 'B066', '8 versions of 142-H1 and 4 poster statics.', 12, 2], [68, 'B064', '8 versions of 290-H5 and 4 poster statics.', 12, 1.5]];
  for (const [h, batch, sum, ads, cr] of days) {
    const id = 'daily-' + date(now - h * H);
    sync(dir, 'set', id, '--status', 'running', '--lane', 'daily', '--request', 'Daily winning ads ' + date(now - h * H), '--session', 'session_01DemoDaily' + batch);
    sync(dir, 'result', id, '--status', 'done', '--batch', batch, '--link', 'https://drive.google.com/drive/folders/demo-' + batch, '--ads', String(ads), '--summary', sum, '--credits', String(cr));
  }
  const ideaId = 'ideas-' + date(now - 50 * H);
  sync(dir, 'set', ideaId, '--status', 'running', '--lane', 'ideas', '--product', 'Vintage Bag', '--session', 'session_01DemoIdeasAuto');
  sync(dir, 'result', ideaId, '--status', 'done', '--batch', 'B065', '--link', 'https://drive.google.com/drive/folders/demo-B065', '--ads', '14',
    '--summary', 'Two new stories for the Vintage Bag built on 290-H5 (the "keys at the bottom" moment) and 6 statics.', '--credits', '64');
  sync(dir, 'balance', '1284');
  // spread the times out like a real week
  const qf = join(dir, 'control', 'queue.json'), sf = join(dir, 'status.json');
  const queue = JSON.parse(await readFile(qf, 'utf8')), st = JSON.parse(await readFile(sf, 'utf8'));
  q.forEach(([, ago], i) => { queue[i].createdAt = now - ago; const r = st.runs[ids[i]]; if (r) { r.createdAt = now - ago; if (r.startedAt) r.startedAt = now - ago + 0.6 * H; } });
  for (const [h] of days) { const r = st.runs['daily-' + date(now - h * H)]; r.createdAt = r.startedAt = now - h * H; r.finishedAt = now - (h - 1.5) * H; }
  { const r = st.runs[ideaId]; r.createdAt = r.startedAt = now - 50 * H; r.finishedAt = now - 46 * H; }
  st.balance.at = now - 0.4 * H;
  await writeFile(qf, JSON.stringify(queue)); await writeFile(sf, JSON.stringify(st));
  return ids;
}
