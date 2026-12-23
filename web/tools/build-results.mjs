#!/usr/bin/env node
// Makes web/index.html (the Results page) from the client dashboard's template, exactly as the live site has it
// (pipeline/ads_dashboard.py --site), plus the site navigation: the Results | Pipelines switch after the logo and a
// sign-out button after the theme button. Nothing else in the page changes.
//
//   node web/tools/build-results.mjs                      the template and data URL from branch claude/nifty-euler-3ckl3i
//   node web/tools/build-results.mjs --template FILE --data-url URL [--out FILE]
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { appNav, signOut, shellCss } from './shell.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const BRANCH = 'claude/nifty-euler-3ckl3i';

export function siteHtml(template, dataUrl) {
  return template.replace('__DATA__', '').replace('__DATA_URL__', dataUrl);   // ads_dashboard.site_html()
}

// The three insertions, each must match exactly once.
export const INSERTS = [
  { find: '</head>', add: shellCss + '\n', before: true },
  { find: /<a class="logo" href="#top">.*?<\/a>/, add: appNav('results') },
  { find: /<button class="tbtn" id="theme"[^>]*>.*?<\/button>/, add: signOut },
];

export function withNav(html) {
  let out = html;
  for (const { find, add, before } of INSERTS) {
    const re = typeof find === 'string' ? new RegExp(find.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&'), 'g') : new RegExp(find.source, 'gs');
    const hits = out.match(re) || [];
    if (hits.length !== 1) throw new Error(`the template changed: ${re} matched ${hits.length} times`);
    out = out.replace(re, m => before ? add + m : m + add);
  }
  return out;
}

function fromGit(path) {
  const root = join(HERE, '..', '..');
  execFileSync('git', ['fetch', '-q', 'origin', BRANCH], { cwd: root, stdio: 'inherit' });
  return execFileSync('git', ['show', 'FETCH_HEAD:' + path], { cwd: root, encoding: 'utf8', maxBuffer: 1 << 26 });
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const arg = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
  const template = arg('--template') ? readFileSync(arg('--template'), 'utf8') : fromGit('pipeline/dashboard_template.html');
  const dataUrl = arg('--data-url') || JSON.parse(fromGit('pipeline/data/dashboard.json')).data_url;
  const out = arg('--out') || join(HERE, '..', 'index.html');
  writeFileSync(out, withNav(siteHtml(template, dataUrl)));
  console.log(JSON.stringify({ out, bytes: readFileSync(out).length }));
}
