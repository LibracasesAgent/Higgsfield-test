# libra-ads.vercel.app: Results + Pipelines (the control center)

One Vercel project (`libra-ads`, prj_1yB3K1IP5VFLHvpKEAr8DGNsJJ3E, team team_JEzb2XcWUlrYFb9Y5z0C7aC1), one login, two pages:

- **Results** (`/`): the client dashboard exactly as it is live today (pipeline/dashboard_template.html through
  ads_dashboard.py --site), plus the site navigation: a Results | Pipelines switch after the logo and a sign-out button.
  `test/results.test.mjs` checks that index.html minus those three insertions is byte for byte the live page.
- **Pipelines** (`/control`): replaces the "Libra Ads Control" claude.ai artifact. The owner's three pipelines
  (2026-12-26), in this order:
  1. **Daily winning ads** (lane `daily`): automatic every day at 18:13 UTC, new versions of the proven winners from
     footage we have. Panel: on/off, winners a day, versions, poster statics, (team) cap, what a run does, recent runs.
  2. **New ideas** (lane `ideas`): automatic every 2 or 3 days for the next bag in the rotation (competitors' winning
     ads compared with our Meta numbers, new ideas on a winner's framework, AI allowed within the cap), plus a request
     box. Panel: on/off, every 2 / 3 days, the bags it takes turns with, video projects 0-3, statics 0-12, (team) cap,
     the next run's date and bag, the rotation, recent runs.
  3. **New products** (lane `newproduct`): a request box.
  4. **More**: Winning ad → versions, Statics only, Weekly review (request boxes).
  5. **Runs**: every run with its status, result (Drive link, ads, summary) and session.
  6. **Credits and limits**: the team login only (balance, reserve, caps, weekly ceiling, floor, dispatcher defaults).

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
| `dev/server.mjs`, `dev/seed.mjs`, `test/`, `tools/` | local server, demo runs (`--demo`, local only), tests, screenshots, Results builder, deploy payload (not deployed) |
| `../pipeline/control_sync.py`, `../pipeline/data/control.json` | the agents' side (below) |

## Routes

| Route | Who | What |
|---|---|---|
| `GET/POST /login`, `GET /logout` | anyone | sign in (`?next=/control` returns there), sign out |
| `/` | signed in | Results |
| `/control` | signed in | Pipelines |
| `GET /api/data` | signed in | the dashboard's data (the public Drive JSON) |
| `GET /api/control` | signed in | `{me, requests, settings, lanes, products, runs, delivered, daily, ideas, status, links}` + for the team `{week, balance, storage}`; never the prompts |
| `POST /api/runs` | team | `{lane, request, fields, override?, auto?}` -> `201 {id, run, prompt}`; `409` balance floor / weekly ceiling (`canOverride`). `{lane: "ideas", auto: true}` = the New ideas schedule's run now (the bag in turn, the schedule's numbers) |
| `POST /api/runs/<id>/cancel` | team | a queued run only; `409` once a session started it |
| `POST /api/settings` | team | a partial change, e.g. `{daily: {enabled: false}}`, `{ideas: {everyDays: 2, products: [...]}}`, `{caps: {ideas: 120}}`; values are clamped |

Lanes: `daily` (Run one now), `ideas` (Run one now = `auto`), `newproduct`, `winners`, `statics`, `review`.

**The client gets no credits or limits, from the server:** `/api/control` for the client role has no `balance`, `week`
(reserve, ceiling), `caps`, `balanceFloor`, dispatcher settings, `storage`, per-run `cap` or `result.credits` (settings =
`{daily, ideas}` only). Its hero stat is the ads delivered in the last 7 days (`delivered`, from the runs' `--ads`).
`test/api.test.mjs` checks every key at every depth.

## Roles

The role sits inside the signed cookie `lc_dash` = `<exp>.<role>.<sig>`, HMAC-SHA256 with `DASH_SECRET`, 30 days.

- **client** = `DASH_USER` / `DASH_PASS` (Wouter): sees Results and Pipelines without any credits or limits (the request
  boxes show as examples), starts and changes nothing.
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

- `control/queue.json`: `[{id, lane, createdAt, cancelled, request, understood, cap, product?, auto?}]` (the dispatcher's index)
- `control/runs/<id>.json`: `{id, lane, request, fields, understood, cap, createdAt, auto?, title, prompt, branch, envId, permMode}`
- `control/settings.json`: `{daily: {enabled, winners, versions, statics}, ideas: {enabled, everyDays (2|3), products [bags, in turn order], projects, statics}, caps: {daily, winners, ideas, newproduct, statics, review}, weekCeiling, balanceFloor, branch, envId, permMode, updatedAt}`.
  Defaults: daily on, 1 winner x 8 versions + 4 statics, cap 20; ideas on, every 3 days, Hobo Bag → Vintage Bag → Hobo 2.0 → Hobo Bag 3-Piece Set, 2 projects + 6 statics, cap 120.

Reads bypass the CDN (`get(..., {useCache: false})`); every write is conditional on the ETag just read (`ifMatch`, or
create-only), and `update()` re-reads and redoes the change on a clash, so two people queuing at once never lose a run.
The store is behind an interface (`api/_lib/store.js`) with a folder backend for the local server and the tests.

Agents -> site, **one public JSON file in Google Drive** (next to the tracker), written only by
`pipeline/control_sync.py`, which re-reads it right before every write:

```
{"version": 1, "updatedAt": <ms>, "balance": {"credits": 1284, "at": <ms>},
 "runs": {"<id>": {"status": "running|needs_attention|done|failed|skipped", "lane", "request", "cap", "createdAt",
                   "product", "auto", "sessionId": "session_...", "startedAt", "finishedAt", "note",
                   "result": {"batch": "B071", "link": "https://drive.google.com/...", "ads": 12, "summary": "...", "credits": 3}}}}
```

`GET /api/control` merges the two: a queue entry without a status is **queued** (or **cancelled**), the status file
wins otherwise; runs the schedules start themselves (ids `daily-YYYY-MM-DD`, `ideas-YYYY-MM-DD[-x]`, no queue entry)
come from the status file and show in Runs and in their panel.

**The New ideas schedule** (`api/_lib/lanes.js` `ideasSchedule` and `control_sync.py due ideas`, same rules, tested
against each other): an ideas run is a run with lane `ideas` that started (running, done, needs attention; a failed or
skipped one does not count); the next is due `everyDays` after the last one's UTC date; its bag is the one after the last
run's bag in `ideas.products` (the first when none ran yet; a manual idea for a bag in the rotation counts too).
Production shows only what the agents write: with no runs yet the page says so (no demo data outside `web/dev`).

## The agents' side: pipeline/control_sync.py

```
python3 pipeline/control_sync.py pending                       # queued, not started, not cancelled: id, lane, title, cap, branch, envId, permMode, prompt
python3 pipeline/control_sync.py set <id> --status running --session <session id>
python3 pipeline/control_sync.py set <id> --status failed --note "<why it could not start>"
python3 pipeline/control_sync.py set daily-<date> --status running --lane daily --request "Daily winning ads <date>" --session <id>
python3 pipeline/control_sync.py due ideas [--date YYYY-MM-DD]  # {"due", "product" (next bag), "last", "next", "everyDays", "projects", "statics", "cap"}
python3 pipeline/control_sync.py set ideas-<date> --status running --lane ideas --product "<bag>" --session <id>
python3 pipeline/control_sync.py result <id> --status done|failed|skipped --batch B0xx --link <Drive url> --ads <n> --summary "<text>" --credits <n>
python3 pipeline/control_sync.py balance <n>
python3 pipeline/control_sync.py settings                       # daily + ideas settings and caps as saved on the page (defaults filled in)
python3 pipeline/control_sync.py setup [--blob-base <url>]      # once (below)
```

The dispatcher, every hour: Higgsfield `balance` -> `control_sync.py balance <n>`; `control_sync.py pending`; for each
run `create_session` (prompt, title, `environment_id` = envId, `permission_mode` = permMode, the repo at `branch`) then
`control_sync.py set <id> --status running --session <new session id>` (on an error: `--status failed --note ...`).
The prompt a run gets is built on the server (`api/_lib/lanes.js` `buildPrompt`, the artifact's wording) and ends with
the `control_sync.py result <id> ... --ads <n>` line. `--lane` and `--product` are kept from a run's first write.

The New ideas schedule needs a daily check (e.g. in the daily scheduled task, after the winners batch): `control_sync.py
due ideas`; when `due` is true, run the New ideas runbook for `product` with `projects` video projects, `statics` statics
and the `cap`, recording itself as `ideas-<date>` with `--lane ideas --product <bag>`.

## Local server and tests

```
node web/dev/server.mjs --dir /tmp/lc-dev [--no-admin] [--dash-data FILE] [--demo]   # http://localhost:3000, client / client-pass, team / team-pass
npm --prefix web test                                                         # 25 tests: roles, prompt, ideas schedule, stores, the API end to end with control_sync.py --local, no credits for the client, Results = live page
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
   Pipelines without forms and without any credits; the team login shows the forms and section 6; save the daily settings once (this writes
   `control/settings.json`, and the store address then shows under "How runs are started"); queue a Weekly review and
   cancel it; `python3 pipeline/control_sync.py pending` sees queued runs.
7. **Switch the agents** from the artifact's database to `control_sync.py`: the dispatcher's instructions (session
   session_015qHDjzdLpz4ycrBhVHpSJS, scheduled task trig_01SuzF7b5ib2eQUzYCTBBN4Q) as in "The agents' side" above, and
   docs/RUNBOOKS.md: Daily batch step 1 reads `control_sync.py settings`; "Record the result" becomes `control_sync.py set
   daily-<date> --status running --lane daily ...` at the start of a scheduled daily run and `control_sync.py result <id>
   ... --ads <n>` at the end of every run; the daily scheduled task also checks `control_sync.py due ideas` (above).
   Then retire the artifact.

Rollback: promote the previous production deployment dpl_FXRcVVst9rEARGpvP6tAt9oepB3h (Vercel MCP `request_promote`
or `request_rollback`); the Blob store and the env vars can stay, the old site ignores them.
