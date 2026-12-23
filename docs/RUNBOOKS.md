# Runbooks: the dashboard pipelines and the daily batch

Every cloud run started from the **Libra Ads Control** dashboard (https://claude.ai/artifact/WzNpKwQp4XfBpdrAw8cD1u) or by
the daily schedule follows one section below, then **Finish** and **Record the result**. Nobody is watching these runs:
never ask a question, decide sensibly, reply once at the end. CLAUDE.md still holds (section 0 setup first, the hard
rules, QA in section 5); where this file is more specific, this file wins.

The owner's goal (2026-12-23): a system that takes a winning ad and makes many versions of it to test, cheaply, every
day, plus two chat pipelines: new ideas and new products. Real people's voices and real footage first; hooks that sound
like a person, never like an AI copywriter (docs/RULEBOOK.md "Human hooks", pipeline/data/hook_library.json,
pipeline/data/scene_openers.json).

## Daily batch

Runs every day by itself (scheduled task "Daily batch") or when someone presses "Queue one run now" on the dashboard.
Budget: the dashboard's daily cap (default 20 credits); the videos cost 0, only AI fixes or statics may cost anything.

1. **Settings.** Read the dashboard settings (Record the result, below, says how to reach the database): document
   `settings/main`, field `daily` = {enabled, winners, versions, statics}; `caps.daily` = the credit cap. If
   `enabled` is false, record the run as `skipped` and stop. Missing settings: winners 1, versions 8, statics 4, cap 20.
2. **Pick the winner(s).** Higgsfield `meta_ads_read` (read only), card `meta_insights`, action `get`, args
   `{"level":"ad","date_preset":"last_7d","fields":"ad_name,spend,purchase_roas,actions","filtering":"[{\"field\":\"spend\",\"operator\":\"GREATER_THAN\",\"value\":1000}]","sort":"spend_descending","limit":25,"action_types":"purchase"}`
   (on "too many rows" or a rate limit: wait a minute, retry with a higher spend floor). Videos only (names with
   `-H<n>` or a video concept number; not statics). Rank by purchases, keep ROAS at or above the account's 7-day ROAS
   (the same call with `"level":"account"`). Take the top ones that were not multiplied in the last 3 days
   (`pipeline/data/batch_ledger.json`: batches whose pipeline is winners and whose winner keys match).
   No Higgsfield tools in this session (a scheduled run without the connector): use the newest research brief instead
   (`--winners latest` reads it, CLAUDE.md section 1), and if it names no prepared winner, rotate through the prepared
   `winner_raws` (not draft, not left out for a dated line), the one multiplied longest ago first. Say which source you used.
3. **Its RAW.** Match each winner to `pipeline/data/clip_bank.json` `winner_raws` (key or `ad`). Not there: prepare it
   (CLAUDE.md section 1, `winner_prep.py "<ad name>" --write`, review the draft like an editor, `--check`, `projects.py
   cadence`); if it cannot be prepared in this run, take the next winner and say so.
4. **Statics sheet** (only when `statics` > 0): `$OUT/ideas.json` with that many statics and 0 projects, all 2D
   (`poster` looks: poster, bigword, split, callout, bigpct: no AI, 0 credits), remakes of the account's current winning
   static ideas (the same Meta call without the video filter; the static winners' words), lines from
   `hook_library.json`, the product's own % on every one; `ideas.py check` must pass.
5. **Plan** into a fresh `OUT=/tmp/run/daily-<date>` (preview first: `python3 pipeline/multiplier.py show <key> --versions <N> --seed $(date +%j)`):
   `python3 pipeline/make_batch.py plan --pipeline winners --winners "<key>[,<key>]" --versions <N> [--statics <S> --ideas $OUT/ideas.json] --seed $(date +%j) --request "Daily batch <date>" --out $OUT`
   then `python3 pipeline/projects.py check --out $OUT --build` (every version opens differently; exit 0).
   Read every warning: a winner left out for a dated or out-of-season line is skipped (take the next one); est_credits
   must fit the cap. Each project = one winner: its cold opens (the creator's own lines), real scene openers
   (`scene_openers.json`) and proof cuts (real footage over the creator's feature lines). 0 credits, 0 voice lines.
6. **Render** detached (`setsid nohup python3 pipeline/make_batch.py render --out $OUT > $OUT/render.log 2>&1 < /dev/null &`,
   statics first with `--only S` when there are any), then **QA** as CLAUDE.md section 5 step 4: every `qa/P*.jpg` (each
   version opens differently, the bag in the cutaways is the story's bag and colour, no face but the RAW's own people,
   captions readable, no black frames), `qa/report.json` (`shot mismatch` or `too short`: that version is not uploaded).
   Specs go to `pipeline/recipes/winners/<date>/daily-<date>` (Finish step 3): the next days' openers rotate from them.
   Then **Finish**.

## Winner versions

The dashboard pipeline "Winning ad → versions". Same as the daily batch steps 2-6, for the winner(s) the request names
(an ad name like `290-H5`, a concept number, or words like "the daughter one": match them to the brief / Meta names and
`winner_raws`). None named: step 2 picks one. Versions: the request's number, else 8. No statics unless the request
asks for them (then step 4). Cap: the dashboard's.

## New ideas

The dashboard pipeline "New ideas": a catalog batch with the strategist step (CLAUDE.md sections S, 3 and 5), built on
a named winner's framework (docs/STORY_SYSTEM.md). Hooks: start from `hook_library.json` / `scene_openers.json`, scene
first and then the line; never the banned AI-copywriter forms (docs/RULEBOOK.md "Human hooks"). Numbers exactly as the
request says (a count not named is 0; no numbers = `--batch`). Run the agent team where CLAUDE.md section A says so,
within the run's credit cap.

## New products

CLAUDE.md section 2, for the folder named (none named: every folder whose `tests` is 0, one run each). The run's cap is
per product.

## Statics only

`plan --statics N --projects 0` with the strategist sheet (CLAUDE.md section S, statics only), `render --only S`,
`upload --only S`. No video, voiceover, presenter or motion still.

## Finish

1. `python3 pipeline/make_batch.py upload --out $OUT` (it syncs the ad tracker; `ad tracker NOT updated` in the run
   report: `python3 pipeline/tracker.py sync --batch <id>`).
2. Refresh the client dashboard (https://libra-ads.vercel.app) from the tracker:
   `git fetch -q origin claude/nifty-euler-3ckl3i && git checkout FETCH_HEAD -- pipeline/ads_dashboard.py pipeline/dashboard_template.html pipeline/data/dashboard.json`
   then `python3 pipeline/ads_dashboard.py --drive` (needs `openpyxl`). Then `git checkout HEAD -- pipeline/data/dashboard.json`
   and delete the two fetched files again if they were not there before, so they don't land in this run's commit.
3. Commit the specs and data files (`make_batch.py specs ... --to pipeline/recipes/<winners|daily|new_products>/<date>/<name>`,
   the ledger, the novelty log, docs/BATCHES.md, a changed product file or clip_bank.json) on this session's branch and push.
4. Delete the run's local videos (`find $OUT -name '*.mp4' -delete`); never anything in Drive.

## Record the result

The dashboard keeps its runs in its database: artifact slug `f2dbdc50-6390-4754-8ed9-12db89f6394c`, collection `runs`,
one document per run (`runs/<run id>`; the run id is in the run's prompt; a scheduled daily run makes its own:
`daily-<YYYY-MM-DD>`). Tools: ToolSearch `select:mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_write`
(or `ArtifactData` where that is the tool this session has).

- A scheduled daily run, at its start: `db_write` op `set` on `runs/daily-<date>` (only if it does not exist yet) with
  `{"lane": "daily", "request": "Daily batch <date>", "cap": <cap>, "startedAt": <epoch ms>, "status": "running",
  "sessionId": "<this session's id: get_session with no id>", "title": "Daily batch <date>"}`.
- Every run, at its end (also when it stopped early): `db_get` the document (for its version), then `db_write` op
  `update` with `ifVersion` and `{"status": "done" | "failed" | "skipped", "result": {"batch": "B0xx", "link": "<Drive
  folder link>", "summary": "<one or two plain sentences: what was made, anything left out>", "credits": <used>}}`.
  A run whose document does not exist (its instructions were copied by hand): `set` it with the same fields.
