---
name: check-dalamud-updates
description: Compare official Dalamud releases and channel observations, assess the impact on a supplied list of plugins, and prepare a patch-day report.
---

# Check Dalamud updates

Identify the previous reviewed tag or commit, the new endpoint, the runtime channel, and the plugins the maintainer wants reviewed. Keep observations for stable and testing channels separate. Record the observation time, tags, commit IDs, API level, and the sources that establish each value. If the prior release is unavailable, record the current snapshot and mark the historical delta unknown.

For a local upstream checkout, run `python "<skill-root>/scripts/collect_state.py" --repo "<checkout>" --old "<old-ref>" --new "<new-ref>" --pretty`. Inspect the actual changes to framework APIs, build dependencies, plugin lifecycle and relevant client structures. Keep raw output private because it includes the checkout path and remote. For pull requests, follow the [PR activity guide](references/pr-activity.md) and verify that the change reached the reviewed endpoint.

For each supplied plugin, inspect its source and resolved dependencies. Record whether an update is required, unnecessary, or undetermined, with a file or symbol and the evidence behind the decision. Keep source findings, build results, and live acceptance separate. For a plugin release comparison, follow the [plugin review workflow](../check-plugin-updates/SKILL.md).

Keep the detailed review and plugin roster in the maintainer's chosen workspace. For a public advisory, report the verified framework change, affected usage patterns, migration guidance, and unresolved questions. For a same-day revision, preserve the previous evidence and timestamp the new observation. When a site handoff is requested, compare its exact file tree with the intended upload using `scripts/compare_upload_tree.py --help`. Publication and implementation require separate authorization.
