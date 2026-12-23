// Storage: the folder backend and the Vercel Blob backend (against a stand-in with @vercel/blob's get / put rules),
// both write only over the version they read; update() re-reads and redoes the change on a clash.
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileStore, blobStore, update, Conflict, PATHS } from '../api/_lib/store.js';

// A stand-in for @vercel/blob: get(path, {access, useCache}) / put(path, body, {allowOverwrite, ifMatch, ...}).
function fakeBlob() {
  const m = new Map(); let n = 0;
  class BlobPreconditionFailedError extends Error { constructor() { super('Precondition failed: ETag mismatch.'); this.name = 'BlobPreconditionFailedError'; } }
  const url = p => 'https://abc123.public.blob.vercel-storage.com/' + p;
  return {
    calls: [],
    async get(p, o) { this.calls.push(['get', p, o]); const b = m.get(p); if (!b) return null; return { statusCode: 200, stream: new Blob([b.body]).stream(), headers: new Headers(), blob: { url: url(p), etag: b.etag } }; },
    async put(p, body, o) {
      this.calls.push(['put', p, o]);
      const cur = m.get(p);
      if (o.ifMatch && (!cur || cur.etag !== o.ifMatch)) throw new BlobPreconditionFailedError();
      if (!o.ifMatch && o.allowOverwrite === false && cur) throw new Error('Vercel Blob: This blob already exists, use `allowOverwrite: true` if you want to overwrite it.');
      const etag = '"e' + (++n) + '"'; m.set(p, { body, etag }); return { url: url(p), etag, pathname: p };
    },
  };
}

async function contract(store) {
  assert.equal(await store.read(PATHS.queue), null);
  const w = await store.write(PATHS.queue, [1], { ifMatch: null });
  await assert.rejects(store.write(PATHS.queue, [2], { ifMatch: null }), Conflict, 'create-only on an existing file');
  const r = await store.read(PATHS.queue);
  assert.deepEqual(r.data, [1]);
  assert.equal(r.etag, w.etag);
  await store.write(PATHS.queue, [1, 2], { ifMatch: r.etag });
  await assert.rejects(store.write(PATHS.queue, [9], { ifMatch: r.etag }), Conflict, 'stale etag');
  // two writers: the second one's first try clashes, update() re-reads and keeps both changes
  let sneaked = false;
  const out = await update(store, PATHS.queue, async q => {
    if (!sneaked) { sneaked = true; await update(store, PATHS.queue, q2 => [...q2, 'other']); }
    return [...q, 'mine'];
  });
  assert.deepEqual(out, [1, 2, 'other', 'mine']);
  assert.deepEqual((await store.read(PATHS.queue)).data, [1, 2, 'other', 'mine']);
  assert.equal(await update(store, PATHS.queue, () => undefined).then(x => x.length), 4, 'undefined = no write');
  await assert.rejects(store.read('../etc/passwd'), /bad path/);
}

test('folder store', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'lc-store-'));
  try { await contract(await fileStore(dir)); } finally { await rm(dir, { recursive: true, force: true }); }
});

test('Vercel Blob store (public, 60 s cache, origin reads, conditional writes)', async () => {
  const sdk = fakeBlob(), store = blobStore(sdk, 'vercel_blob_rw_test');
  await contract(store);
  const puts = sdk.calls.filter(c => c[0] === 'put').map(c => c[2]);
  assert.ok(puts.every(o => o.access === 'public' && o.cacheControlMaxAge === 60 && o.addRandomSuffix === false && o.contentType === 'application/json' && o.token === 'vercel_blob_rw_test'));
  assert.ok(sdk.calls.filter(c => c[0] === 'get').every(c => c[2].useCache === false && c[2].access === 'public'));
  assert.equal(store.base, 'https://abc123.public.blob.vercel-storage.com');
});
