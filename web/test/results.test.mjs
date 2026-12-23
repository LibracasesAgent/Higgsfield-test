// Results (index.html) is the live dashboard page plus the site navigation and nothing else.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { appNav, signOut, shellCss } from '../tools/shell.mjs';
import { withNav } from '../tools/build-results.mjs';

const WEB = join(dirname(fileURLToPath(import.meta.url)), '..');
// sha1 of the live site's index.html (Vercel deployment dpl_FXRcVVst9rEARGpvP6tAt9oepB3h, file uid) when this was built.
// After `node tools/build-results.mjs` picks up a newer template, update it (the test prints the new value).
const LIVE_SHA1 = 'c7a85498c1ecbb4e34306fb3c69b24056f1ec924';

test('index.html minus the navigation is the live dashboard page, byte for byte', () => {
  const html = readFileSync(join(WEB, 'index.html'), 'utf8');
  let page = html;
  for (const s of [shellCss + '\n', appNav('results'), signOut]) {
    assert.equal(page.split(s).length, 2, 'inserted exactly once: ' + s.slice(0, 50));
    page = page.replace(s, '');
  }
  assert.equal(withNav(page), html, 'build-results.mjs makes exactly this page');
  const sha = createHash('sha1').update(page).digest('hex');
  assert.equal(sha, LIVE_SHA1, `the dashboard page changed (new sha1 ${sha}): if that is the newer template, update LIVE_SHA1`);
});

test('both pages share the navigation and the sign-out', () => {
  const control = readFileSync(join(WEB, 'control.html'), 'utf8');
  assert.ok(control.includes(appNav('pipelines').replace('<span class="brk" aria-hidden="true"></span>', '')), 'same switch, Pipelines current');
  assert.ok(control.includes(signOut));
  assert.ok(control.includes(shellCss));
});
