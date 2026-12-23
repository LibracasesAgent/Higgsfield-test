// POST /api/settings (team login): change the daily batch settings, the credit caps and the dispatcher's defaults.
// Body = the changed part, e.g. {daily: {enabled: false}} or {caps: {daily: 30}}. Values out of range are clamped.
import { gate, send, fail, body, requestsState } from './_lib/http.js';
import { PATHS, update } from './_lib/store.js';
import { settingsOf, mergeSettings } from './_lib/lanes.js';

export default async function handler(req, res) {
  const role = await gate(req, res, { method: 'POST', admin: true });
  if (!role) return;
  try {
    const rq = await requestsState();
    if (!rq.on) return send(res, 503, { error: 'Settings can\'t be saved: the run queue is not connected yet.' });
    const patch = await body(req);
    const saved = await update(rq.store, PATHS.settings, cur => ({ ...mergeSettings(settingsOf(cur), patch), updatedAt: Date.now() }));
    send(res, 200, { settings: settingsOf(saved), base: rq.store.base });
  } catch (e) { fail(res, e); }
}
