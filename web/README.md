# libra-ads.vercel.app: Results + Pipelines (the control center)

One Vercel project (`libra-ads`, prj_1yB3K1IP5VFLHvpKEAr8DGNsJJ3E, team team_JEzb2XcWUlrYFb9Y5z0C7aC1), one login, two pages:

- **Results** (`/`): the client dashboard exactly as it is live today (pipeline/dashboard_template.html through
  ads_dashboard.py --site), plus the site navigation: a Results | Pipelines switch after the logo and a sign-out button.
  `test/results.test.mjs` checks that index.html minus those three insertions is byte for byte the live page.
- **Pipelines** (`/control`): replaces the "Libra Ads Control" claude.ai artifact. Daily batches (on/off, numbers, cap,
  what a run does, recent runs), the three pipelines with a request box each (Winning ad → versions, New ideas, New
  products) plus Statics only and Weekly review, every run with its status and result, the Higgsfield balance, the
  limits, links to the ad tracker and Results.

No AI runs in the site and there is no Anthropic API key: a request is **queued**; an hourly scheduled Claude session
(the dispatcher) starts a Claude Code cloud session for it on the owner's Claude account; the run records its result
with `pipeline/control_sync.py`, and the page shows it.

## Files

| Path | What |
|---|---|
| `middleware.js` | the login page and the gate in front of every path (Vercel Routing Middleware) |
| `index.html` | Results (made by `tools/build-results.mjs`, don't edit by hand) |
| `control.html`, `assets/control.css`, `assets/control.js` | Pipelines |
| `assets/shell.css` | the navigation both pages share |
| `api/data.js` | GET the dashboard data (the live function, ESM) |
| `api/control.js` | GET everything Pipelines shows |
| `api/runs/index.js` | POST queue a run (team) |
| `api/runs/[id]/cancel.js` | POST cancel a queued run (team) |
| `api/settings.js` | POST change the daily settings / limits (team) |
| `api/_lib/` | auth (cookie + roles), store (Blob / folder), lanes (pipelines, defaults, the prompt), http helpers |
| `package.json`, `vercel.json` | `"type": "module"`, `@vercel/blob` 3.0.1; clean URLs and a few security headers |
| `dev/server.mjs`, `test/`, `tools/` | local server, tests, screenshots, Results builder, deploy payload (not deployed) |
| `../pipeline/control_sync.py`, `../pipeline/data/control.json` | the agents' side (below) |

## Routes

| Route | Who | What |
|---|---|---|
| `GET/POST /login`, `GET /logout` | anyone | sign in (`?next=/control` returns there), sign out |
| `/` | signed in | Results |
| `/control` | signed in | Pipelines |
| `GET /api/data` | signed in | the dashboard's data (the public Drive JSON) |
| `GET /api/control` | signed in | `{me, requests, settings, lanes, runs, week, balance, status, daily, links, storage?}`; never the prompts |
| `POST /api/runs` | team | `{lane, request, fields, override?}` -> `201 {id, run, prompt}`; `409` balance floor / weekly ceiling (`canOverride`) |
| `POST /api/runs/<id>/cancel` | team | a queued run only; `409` once a session started it |
| `POST /api/settings` | team | a partial change, e.g. `{daily: {enabled: false}}`, `{caps: {daily: 30}}`; values are clamped |

Lanes: `daily` (Run one now), `winners`, `ideas`, `newproduct`, `statics`, `review`.

## Roles

The role sits inside the signed cookie `lc_dash` = `<exp>.<role>.<sig>`, HMAC-SHA256 with `DASH_SECRET`, 30 days.

- **client** = `DASH_USER` / `DASH_PASS`: sees Results and everything on Pipelines (requests shown as examples), starts
  and changes nothing.
- **admin** (the "team login") = `ADMIN_USER` / `ADMIN_PASS`: also queues and cancels runs and saves settings and limits.
  The admin cookie's signature includes a fingerprint of the admin username + password, so changing `ADMIN_PASS` or
  removing the admin vars signs every admin out. Without `ADMIN_USER` / `ADMIN_PASS` there is no admin login and
  Pipelines says "Requests are off".
- A cookie from before roles (`<exp>.<sig>`, what the live site hands out today) stays valid as a client until it
  expires: nobody is signed out by the deploy.
- POSTs also refuse a foreign `Origin` (the cookie is SameSite=Lax as well).

## Environment variables (names only)

| Name | Set by | Needed for |
|---|---|---|
| `DASH_USER`, `DASH_PASS`, `DASH_SECRET` | already on the project | the client login and the cookie key |
| `ADMIN_USER`, `ADMIN_PASS` | new, optional | the team login (requests on) |
| `BLOB_READ_WRITE_TOKEN` | connecting the Blob store to the project | the queue, the runs, the settings |
| `CONTROL_STATUS_URL` | new | the agents' public status file in Drive (`control_sync.py setup` prints it) |
| `CONTROL_STORE_DIR` | local only | a folder instead of Blob (dev server, tests) |

## Storage

Site -> agents, **Vercel Blob**, public, `cacheControlMaxAge` 60, fixed paths (`addRandomSuffix: false`):

- `control/queue.json`: `[{id, lane, createdAt, cancelled, request, understood, cap}]` (the dispatcher's index)
- `control/runs/<id>.json`: `{id, lane, request, fields, understood, cap, createdAt, title, prompt, branch, envId, permMode}`
- `control/settings.json`: `{daily: {enabled, winners, versions, statics}, caps: {daily, winners, ideas, newproduct, statics, review}, weekCeiling, balanceFloor, branch, envId, permMode, updatedAt}`

Reads bypass the CDN (`get(..., {useCache: false})`); every write is conditional on the ETag just read (`ifMatch`, or
create-only), and `update()` re-reads and redoes the change on a clash, so two people queuing at once never lose a run.
The store is behind an interface (`api/_lib/store.js`) with a folder backend for the local server and the tests.

Agents -> site, **one public JSON file in Google Drive** (next to the tracker), written only by
`pipeline/control_sync.py`, which re-reads it right before every write:

```
{"version": 1, "updatedAt": <ms>, "balance": {"credits": 1284, "at": <ms>},
 "runs": {"<id>": {"status": "running|needs_attention|done|failed|skipped", "lane", "request", "cap", "createdAt",
                   "sessionId": "session_...", "startedAt", "finishedAt", "note",
                   "result": {"batch": "B071", "link": "https://drive.google.com/...", "summary": "...", "credits": 3}}}}
```

`GET /api/control` merges the two: a queue entry without a status is **queued** (or **cancelled**), the status file
wins otherwise; runs that were never queued (the scheduled daily batch, id `daily-YYYY-MM-DD`) come from the status file.

## The agents' side: pipeline/control_sync.py

```
python3 pipeline/control_sync.py pending                       # queued, not started, not cancelled: id, lane, title, cap, branch, envId, permMode, prompt
python3 pipeline/control_sync.py set <id> --status running --session <session id>
python3 pipeline/control_sync.py set <id> --status failed --note "<why it could not start>"
python3 pipeline/control_sync.py set daily-<date> --status running --request "Daily batch <date>" --session <id>
python3 pipeline/control_sync.py result <id> --status done|failed|skipped --batch B0xx --link <Drive url> --summary "<text>" --credits <n>
python3 pipeline/control_sync.py balance <n>
python3 pipeline/control_sync.py settings                       # the daily settings + caps as saved on the page (defaults filled in)
python3 pipeline/control_sync.py setup [--blob-base <url>]      # once (below)
```

The dispatcher, every hour: Higgsfield `balance` -> `control_sync.py balance <n>`; `control_sync.py pending`; for each
run `create_session` (prompt, title, `environment_id` = envId, `permission_mode` = permMode, the repo at `branch`) then
`control_sync.py set <id> --status running --session <new session id>` (on an error: `--status failed --note ...`).
The prompt a run gets is built on the server (`api/_lib/lanes.js` `buildPrompt`, the artifact's wording) and ends with
the `control_sync.py result <id> ...` line.

## Local server and tests

```
node web/dev/server.mjs --dir /tmp/lc-dev [--no-admin] [--dash-data FILE]     # http://localhost:3000, client / client-pass, team / team-pass
npm --prefix web test                                                         # 19 tests: roles, prompt, stores, the API end to end with control_sync.py --local, Results = live page
python3 pipeline/tests/test_control_sync.py
node web/test/shots.mjs --out /tmp/run/web-shots [--dash-data FILE]          # screenshots (Playwright + Chromium), demo runs in every state
```

## Deploy (after the owner approves; in this order)

1. **Results up to date:** `node web/tools/build-results.mjs` (takes the newest template and data URL from branch
   `claude/nifty-euler-3ckl3i`), then `npm --prefix web test`. If the dashboard template changed since this was built,
   `results.test.mjs` names the new sha1: update `LIVE_SHA1` after checking the diff is the template's own.
2. **Blob store:** Vercel MCP `create_storage_stores_blob` with `teamId` team_JEzb2XcWUlrYFb9Y5z0C7aC1 and
   `requestBody` `{"name": "libra-ads-control", "access": "public", "region": "iad1", "projectId": "prj_1yB3K1IP5VFLHvpKEAr8DGNsJJ3E"}`.
   That connects it and adds `BLOB_READ_WRITE_TOKEN` to the project. The result holds credentials: never print it.
   Its public base URL is `https://<store id without "store_", lower case>.public.blob.vercel-storage.com`.
3. **The status file:** `python3 pipeline/control_sync.py setup --blob-base <that base URL>` (creates the public Drive
   file next to the tracker, writes `pipeline/data/control.json`); commit `pipeline/data/control.json`.
4. **Env vars** (Vercel MCP `create_project_env`, project prj_1yB3K1IP5VFLHvpKEAr8DGNsJJ3E, target production):
   `ADMIN_USER` and `ADMIN_PASS` (type sensitive or encrypted; the values the owner chooses, typed by him or passed without printing),
   `CONTROL_STATUS_URL` = the `status_url` from step 3 (plain).
5. **Deploy** the way every libra-ads deployment so far was made (API, inline files, target production, no git):
   `node web/tools/deploy-payload.mjs --out /tmp/run/libra-ads-deploy.json`, then Vercel MCP `create_deployment` with
   `teamId` team_JEzb2XcWUlrYFb9Y5z0C7aC1 and `requestBody` = `{"name": "libra-ads", "project": "prj_1yB3K1IP5VFLHvpKEAr8DGNsJJ3E",
   "target": "production", "files": <the payload's files>, "projectSettings": {"framework": null}}`. It now has a
   package.json, so the build installs `@vercel/blob`; watch it to READY (`get_deployment`).
6. **Check:** `/login` loads; signing in with the client login shows Results (unchanged, with the switch) and
   Pipelines without forms; the team login shows the forms; save the daily settings once (this writes
   `control/settings.json`, and the store address then shows under "How runs are started"); queue a Weekly review and
   cancel it; `python3 pipeline/control_sync.py pending` sees queued runs.
7. **Switch the agents** from the artifact's database to `control_sync.py`: the dispatcher's instructions (session
   session_015qHDjzdLpz4ycrBhVHpSJS, scheduled task trig_01SuzF7b5ib2eQUzYCTBBN4Q) as in "The agents' side" above, and
   docs/RUNBOOKS.md: Daily batch step 1 reads `control_sync.py settings`; "Record the result" becomes `control_sync.py set
   daily-<date> --status running ...` at the start of a scheduled daily run and `control_sync.py result <id> ...` at the
   end of every run. Then retire the artifact.

Rollback: promote the previous production deployment dpl_FXRcVVst9rEARGpvP6tAt9oepB3h (Vercel MCP `request_promote`
or `request_rollback`); the Blob store and the env vars can stay, the old site ignores them.
