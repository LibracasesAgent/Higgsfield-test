// Storage for what the site writes for the agents (the queue, the runs, the settings): JSON documents by path.
//
//   control/queue.json         [{id, lane, createdAt, cancelled, request, understood, cap}]   the index the dispatcher reads
//   control/runs/<id>.json     {id, lane, request, fields, understood, cap, createdAt, title, prompt, branch, envId, permMode}
//   control/settings.json      the daily batch settings and the credit caps
//
// Production: Vercel Blob (public, cacheControlMaxAge 60) through @vercel/blob with BLOB_READ_WRITE_TOKEN; reads bypass the
// CDN (useCache: false) and every write is conditional on the ETag it read (update() re-reads and retries on a clash).
// Tests and the local server: a folder (CONTROL_STORE_DIR) with the same paths and the same ETag rules.
export class Conflict extends Error {
  constructor(path) { super('changed by someone else: ' + path); this.name = 'Conflict'; }
}

export const PATHS = {
  queue: 'control/queue.json',
  run: id => `control/runs/${id}.json`,
  settings: 'control/settings.json',
};

const okPath = p => /^control\/[a-z0-9/_-]+\.json$/i.test(p) && !p.includes('..');

// ---------------------------------------------------------------- folder backend (local)
export async function fileStore(dir) {
  const fs = await import('node:fs/promises');
  const { createHash } = await import('node:crypto');
  const { join, dirname } = await import('node:path');
  const tag = text => '"' + createHash('sha1').update(text).digest('hex') + '"';
  const full = p => { if (!okPath(p)) throw new Error('bad path ' + p); return join(dir, p); };
  async function raw(p) {
    try { return await fs.readFile(full(p), 'utf8'); } catch (e) { if (e.code === 'ENOENT') return null; throw e; }
  }
  return {
    kind: 'file',
    base: 'file://' + dir,
    async read(p) {
      const text = await raw(p);
      return text == null ? null : { data: JSON.parse(text), etag: tag(text) };
    },
    async write(p, data, { ifMatch } = {}) {
      const cur = await raw(p);
      if (ifMatch === null && cur != null) throw new Conflict(p);
      if (typeof ifMatch === 'string' && (cur == null || tag(cur) !== ifMatch)) throw new Conflict(p);
      const text = JSON.stringify(data, null, 1);
      await fs.mkdir(dirname(full(p)), { recursive: true });
      const tmp = full(p) + '.' + process.pid + '.' + Math.random().toString(36).slice(2) + '.tmp';
      await fs.writeFile(tmp, text);
      await fs.rename(tmp, full(p));
      return { etag: tag(text), url: 'file://' + full(p) };
    },
  };
}

// ---------------------------------------------------------------- Vercel Blob backend (production)
// sdk = the @vercel/blob module (or a stand-in with the same get / put in the tests).
export function blobStore(sdk, token) {
  return {
    kind: 'blob',
    base: null,                                   // known after the first read or write: https://<store>.public.blob.vercel-storage.com
    async read(p) {
      if (!okPath(p)) throw new Error('bad path ' + p);
      const r = await sdk.get(p, { access: 'public', useCache: false, token });
      if (!r || r.statusCode !== 200 || !r.stream) return null;
      const text = await new Response(r.stream).text();
      this.base ||= baseOf(r.blob.url, p);
      return { data: JSON.parse(text), etag: r.blob.etag };
    },
    async write(p, data, { ifMatch } = {}) {
      if (!okPath(p)) throw new Error('bad path ' + p);
      const opts = { access: 'public', contentType: 'application/json', addRandomSuffix: false, cacheControlMaxAge: 60, token };
      if (ifMatch === null) opts.allowOverwrite = false;           // create only
      else if (typeof ifMatch === 'string') opts.ifMatch = ifMatch; // only over the version we read
      else opts.allowOverwrite = true;
      try {
        const r = await sdk.put(p, JSON.stringify(data, null, 1), opts);
        this.base ||= baseOf(r.url, p);
        return { etag: r.etag, url: r.url };
      } catch (e) {
        // @vercel/blob 3 throws BlobPreconditionFailedError (its .name stays "Error") for a stale ETag, and a BlobError
        // saying the blob already exists for a create-only write over an existing one.
        const pre = sdk.BlobPreconditionFailedError && e instanceof sdk.BlobPreconditionFailedError;
        const name = `${e?.constructor?.name || ''} ${e?.name || ''}`;
        if (pre || /PreconditionFailed/.test(name) || /precondition|already exists/i.test(e?.message || '')) throw new Conflict(p);
        throw e;
      }
    },
  };
}

const baseOf = (url, p) => (url && url.endsWith('/' + p)) ? url.slice(0, -(p.length + 1)) : null;

// The store this deployment uses, or null when none is set up (then requests are off).
export async function openStore(env = process.env) {
  if (env.BLOB_READ_WRITE_TOKEN) return blobStore(await import('@vercel/blob'), env.BLOB_READ_WRITE_TOKEN);
  if (env.CONTROL_STORE_DIR) return fileStore(env.CONTROL_STORE_DIR);
  return null;
}

// Read a document, change it with fn(current or null) and write it back only over the version read; on a clash, read
// again and redo fn (up to `tries` times). fn returns the new document, or undefined to write nothing.
export async function update(store, p, fn, tries = 6) {
  for (let i = 0; ; i++) {
    const cur = await store.read(p);
    const next = await fn(cur ? structuredClone(cur.data) : null);
    if (next === undefined) return cur ? cur.data : null;
    try {
      await store.write(p, next, { ifMatch: cur ? cur.etag : null });
      return next;
    } catch (e) {
      if (!(e instanceof Conflict) || i >= tries - 1) throw e;
      await new Promise(r => setTimeout(r, 60 * (i + 1) + Math.random() * 60));
    }
  }
}
