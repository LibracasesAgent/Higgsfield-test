#!/usr/bin/env node
// The files of the site, as the `files` list of a Vercel deployment made through the API (the way the live
// libra-ads deployments are made: Vercel MCP create_deployment with inline files, target production).
// Only what the site needs: no dev server, tests, tools or README.
//
//   node web/tools/deploy-payload.mjs [--out FILE]      -> {"name","project","target","files":[{file,data,encoding}]}
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const WEB = join(dirname(fileURLToPath(import.meta.url)), '..');
const TOP = ['package.json', 'vercel.json', 'middleware.js', 'index.html', 'control.html'];
const DIRS = ['api', 'assets'];

function walk(d) {
  return readdirSync(d).flatMap(n => { const p = join(d, n); return statSync(p).isDirectory() ? walk(p) : [p]; });
}
export function deployFiles() {
  const paths = [...TOP.map(f => join(WEB, f)), ...DIRS.flatMap(d => walk(join(WEB, d)))];
  return paths.map(p => ({ file: relative(WEB, p).split('\\').join('/'), data: readFileSync(p, 'utf8'), encoding: 'utf-8' }));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const payload = { name: 'libra-ads', project: 'prj_1yB3K1IP5VFLHvpKEAr8DGNsJJ3E', target: 'production', files: deployFiles() };
  const i = process.argv.indexOf('--out');
  const text = JSON.stringify(payload);
  if (i > 0) { writeFileSync(process.argv[i + 1], text); console.log(JSON.stringify({ out: process.argv[i + 1], files: payload.files.map(f => f.file), bytes: text.length })); }
  else process.stdout.write(text);
}
