# Libra Ads Control (dashboard)

`libra-ads.html` is the source of the claude.ai artifact https://claude.ai/artifact/WzNpKwQp4XfBpdrAw8cD1u
(private to its owner; share it from the page's Share menu).

- Five pipelines, each with its own chat: Winners, Weekly batch, Statics only, New product, Weekly review.
- The chat (Claude, through the viewer's own login) reads a request into product / statics / projects / theme.
- **Run** starts a Claude Code cloud session (`create_session` on the Claude Code Remote connector) with a prompt
  that names the pipeline, its hard limits and its credit cap; the session follows CLAUDE.md as for a Slack request.
- Guards before Run: the Higgsfield balance must stay above the floor; runs of the last 7 days are summed against
  the weekly ceiling (a checkbox overrides it). Statics only always plans `--projects 0`.
- Settings (caps, weekly ceiling, balance floor, code branch, environment, permission mode) live in the
  artifact's database (`settings/main`, editors only); started runs in `runs`.

To change it: edit this file and republish it to the same artifact URL.
