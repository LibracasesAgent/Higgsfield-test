// POST /api/runs/<id>/cancel (team login): take a queued run off the queue. A run a session has already started can't be
// cancelled here (stop it from its Claude session).
import { gate, send, fail, requestsState, readStatus } from '../../_lib/http.js';
import { PATHS, update } from '../../_lib/store.js';
import { validRunId } from '../../_lib/lanes.js';

export default async function handler(req, res) {
  const role = await gate(req, res, { method: 'POST', admin: true });
  if (!role) return;
  try {
    const id = req.query && req.query.id;
    if (!validRunId(id)) return send(res, 404, { error: 'No such run.' });
    const rq = await requestsState();
    if (!rq.on) return send(res, 503, { error: 'Requests are off.' });
    const status = await readStatus();
    const a = status.data && status.data.runs && status.data.runs[id];
    if (a && a.status && a.status !== 'queued')
      return send(res, 409, { error: 'This run has already started. Stop it from its Claude session.' });
    let found = false;
    await update(rq.store, PATHS.queue, q => {
      const list = Array.isArray(q) ? q : [];
      const it = list.find(x => x && x.id === id);
      if (!it) return undefined;
      found = true;
      if (it.cancelled) return undefined;
      it.cancelled = true; it.cancelledAt = Date.now();
      return list;
    });
    if (!found) return send(res, 404, { error: 'No such run.' });
    send(res, 200, { id, status: 'cancelled' });
  } catch (e) { fail(res, e); }
}
