// GET /api/control: everything the Pipelines page shows. The queue and the settings (what the site wrote) merged with the
// agents' status file (what the runs did, the Higgsfield balance). Never the prompts.
// The client login gets no credits and no limits at all: no balance, no caps, no reserve, no credits per run (removed
// here, on the server, not only hidden in the page).
import { gate, send, fail, readStatus, readQueue, readSettings } from './_lib/http.js';
import { openStore } from './_lib/store.js';
import { adminOn } from './_lib/auth.js';
import { publicLanes, settingsOf, clientSettings, mergeRuns, clientRun, reservedThisWeek, deliveredThisWeek, ideasSchedule, nextDaily,
  DAILY_TIME, TRACKER_URL, PRODUCTS, NEW_PRODUCT_FOLDERS } from './_lib/lanes.js';

export default async function handler(req, res) {
  const role = await gate(req, res, { method: 'GET' });
  if (!role) return;
  try {
    const env = process.env, admin = role === 'admin';
    const store = await openStore(env);
    const [queue, stored, status] = await Promise.all([readQueue(store), readSettings(store), readStatus(env)]);
    const settings = settingsOf(stored);
    const runs = mergeRuns(queue, status.data);
    const now = Date.now();
    const why = !adminOn(env) ? 'no-admin' : !store ? 'no-store' : null;
    const bal = status.data && status.data.balance;
    const out = {
      me: { role, canRequest: admin && !why },
      requests: { on: !why, why },
      settings: admin ? settings : clientSettings(settings),
      lanes: publicLanes(),
      products: PRODUCTS,
      folders: NEW_PRODUCT_FOLDERS,
      runs: runs.slice(0, 60).map(r => admin ? r : clientRun(r)),
      delivered: deliveredThisWeek(runs, now),
      daily: { schedule: DAILY_TIME, nextAt: nextDaily(now) },
      ideas: ideasSchedule(runs, settings, now),
      status: { ok: status.ok, why: status.why, updatedAt: status.data ? +status.data.updatedAt || null : null },
      links: { tracker: TRACKER_URL, results: '/' },
      now,
    };
    if (admin) {
      out.week = { reserved: Math.round(reservedThisWeek(runs, now) * 10) / 10, ceiling: settings.weekCeiling };
      out.balance = bal && Number.isFinite(+bal.credits) ? { credits: +bal.credits, at: +bal.at || null } : null;
      out.storage = { kind: store ? store.kind : null, base: store ? store.base : null };
    }
    send(res, 200, out);
  } catch (e) { fail(res, e); }
}
