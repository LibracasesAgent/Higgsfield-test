// POST /api/runs (team login): queue a run. Body {lane, request, fields, override}. The prompt is built here, on the
// server, and stored with the run for the dispatcher; the queue index gets one line. Guards as the artifact had them:
// the Higgsfield balance must stay above the floor, and the 7-day total of caps under the weekly ceiling unless overridden.
import { gate, send, fail, body, requestsState, readStatus, readSettings } from '../_lib/http.js';
import { PATHS, update } from '../_lib/store.js';
import { laneOf, fieldsOf, requestText, settingsOf, capOf, buildPrompt, runTitle, newRunId, mergeRuns, reservedThisWeek } from '../_lib/lanes.js';

export default async function handler(req, res) {
  const role = await gate(req, res, { method: 'POST', admin: true });
  if (!role) return;
  try {
    const rq = await requestsState();
    if (!rq.on) return send(res, 503, { error: rq.why === 'no-admin' ? 'Requests are off.' : 'Requests are off: the run queue is not connected yet.' });
    const b = await body(req);
    const l = laneOf(b.lane);
    if (!l) return send(res, 400, { error: 'Pick a pipeline.' });
    const request = l.auto ? 'Daily batch, queued by hand' : requestText(b.request);
    const fields = fieldsOf(l.id, b.fields);
    if (l.needsText && !request) return send(res, 400, { error: 'Describe the idea in a few words.' });

    const store = rq.store;
    const [stored, status, queueDoc] = await Promise.all([readSettings(store), readStatus(), store.read(PATHS.queue)]);
    const settings = settingsOf(stored), cap = capOf(settings, l.id);
    const bal = status.data && status.data.balance && Number.isFinite(+status.data.balance.credits) ? +status.data.balance.credits : null;
    if (l.id !== 'review' && bal != null && bal - cap < settings.balanceFloor)
      return send(res, 409, { error: `Higgsfield has ${bal} credits. This run may use up to ${cap}, which would take it under the floor of ${settings.balanceFloor}.`, block: 'balance' });
    const runs = mergeRuns(Array.isArray(queueDoc?.data) ? queueDoc.data : [], status.data);
    const week = reservedThisWeek(runs);
    if (cap && week + cap > settings.weekCeiling && b.override !== true)
      return send(res, 409, { error: `Runs of the last 7 days reserve ${Math.round(week)} credits. This one adds up to ${cap}, past the weekly ceiling of ${settings.weekCeiling}.`, block: 'week', canOverride: true });

    const now = Date.now(), id = newRunId(now);
    const understood = l.understood(fields, settings);
    const run = {
      id, lane: l.id, request, fields, understood, cap, createdAt: now,
      title: runTitle(l.id, request, fields),
      branch: settings.branch, envId: settings.envId, permMode: settings.permMode,
      prompt: buildPrompt({ id, lane: l.id, request, fields, settings, now }),
    };
    await store.write(PATHS.run(id), run, { ifMatch: null });
    await update(store, PATHS.queue, q => {
      const list = Array.isArray(q) ? q : [];
      list.push({ id, lane: l.id, createdAt: now, cancelled: false, request, understood, cap });
      return list.slice(-500);
    });
    send(res, 201, { id, run: { ...run, prompt: undefined }, prompt: run.prompt });
  } catch (e) { fail(res, e); }
}
