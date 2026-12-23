// GET /api/control: everything the Pipelines page shows, for either role. The queue and the settings (what the site wrote)
// merged with the agents' status file (what the runs did, the Higgsfield balance). Never the prompts.
import { gate, send, fail, readStatus, readQueue, readSettings } from './_lib/http.js';
import { openStore } from './_lib/store.js';
import { adminOn } from './_lib/auth.js';
import { publicLanes, settingsOf, mergeRuns, reservedThisWeek, nextDaily, DAILY_TIME, TRACKER_URL, PRODUCTS, NEW_PRODUCT_FOLDERS } from './_lib/lanes.js';

export default async function handler(req, res) {
  const role = await gate(req, res, { method: 'GET' });
  if (!role) return;
  try {
    const env = process.env;
    const store = await openStore(env);
    const [queue, stored, status] = await Promise.all([readQueue(store), readSettings(store), readStatus(env)]);
    const settings = settingsOf(stored);
    const runs = mergeRuns(queue, status.data);
    const now = Date.now();
    const why = !adminOn(env) ? 'no-admin' : !store ? 'no-store' : null;
    const bal = status.data && status.data.balance;
    send(res, 200, {
      me: { role, canRequest: role === 'admin' && !why },
      requests: { on: !why, why },
      settings: role === 'admin' ? settings : { ...settings, branch: undefined, envId: undefined, permMode: undefined },
      lanes: publicLanes(),
      products: PRODUCTS,
      folders: NEW_PRODUCT_FOLDERS,
      runs: runs.slice(0, 60),
      week: { reserved: Math.round(reservedThisWeek(runs, now) * 10) / 10, ceiling: settings.weekCeiling },
      balance: bal && Number.isFinite(+bal.credits) ? { credits: +bal.credits, at: +bal.at || null } : null,
      status: { ok: status.ok, why: status.why, updatedAt: status.data ? +status.data.updatedAt || null : null },
      daily: { schedule: DAILY_TIME, nextAt: nextDaily(now) },
      links: { tracker: TRACKER_URL, results: '/' },
      storage: role === 'admin' ? { kind: store ? store.kind : null, base: store ? store.base : null } : undefined,
      now,
    });
  } catch (e) { fail(res, e); }
}
