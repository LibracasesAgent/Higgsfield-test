# Libra Ads Control (dashboard)

`libra-ads.html` is the source of the claude.ai artifact https://claude.ai/artifact/WzNpKwQp4XfBpdrAw8cD1u
(private to its owner; share it from the page's Share menu).

- Five pipelines, each with its own chat: Winners, Weekly batch, Statics only, New product, Weekly review.
- The chat (Claude, through the viewer's own login) reads a request into product / statics / projects / theme.
- **Run** queues the run in the artifact's database (`runs`, status `queued`, with the full session prompt that names
  the pipeline, its hard limits and its credit cap). Pages can't reach the Claude Code Remote connector on this
  account, so a dispatcher does the starting: the cloud session "Dashboard dispatcher (Libra Ads Control)"
  (session_015qHDjzdLpz4ycrBhVHpSJS), woken hourly by the scheduled task trig_01SuzF7b5ib2eQUzYCTBBN4Q, starts each
  queued run with `create_session` (repo, branch, environment and permission mode from the document) and moves its
  status to running / done / failed. The run itself follows CLAUDE.md as for a Slack request.
- Only editors of the artifact can queue runs (db rule `runs` write: admin), so nobody with view access can start one.
- Guards before Run: the Higgsfield balance must stay above the floor; runs of the last 7 days are summed against
  the weekly ceiling (a checkbox overrides it). Statics only always plans `--projects 0`.
- Settings (caps, weekly ceiling, balance floor, code branch, environment, permission mode) live in the
  artifact's database (`settings/main`, editors only); started runs in `runs`.

To change it: edit this file and republish it to the same artifact URL.
