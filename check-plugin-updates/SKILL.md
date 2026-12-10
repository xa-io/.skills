---
name: check-plugin-updates
description: Review the change between two releases or commits of a named Dalamud plugin and assess its compatibility against current framework evidence.
---

# Check Plugin Updates

Identify the requested plugin, its public upstream repository or supplied source, and the baseline previously reviewed or deployed. Resolve the new tag, commit, release date, and release notes. Record incomplete history or ambiguous release mapping before drawing compatibility conclusions.

When the user supplies a local framework findings directory with a reviewed manifest, run `python "<skill-root>/scripts/resolve_findings.py" --root "<findings-directory>" --project "<name>"`. Verify the linked evidence and follow [the freshness contract](references/freshness-and-handoff.md). If no reviewed evidence covers the target version, identify that coverage gap.

1. Compare the baseline and endpoint over the exact commit range or retained snapshots. Inspect source files, project and package changes, linked source, and lockfiles.
2. Map potentially relevant API, dependency, lifecycle, IPC, and native compatibility changes to the plugin's actual compilation inputs. Mark deferred runtime verification separately from source findings.
3. Report the old and new endpoints, evidence and source locations, confirmed changes, any missing material, and the next verification step. Use repository-relative paths in shareable output.

For an owner or distribution feed, follow the [author and distribution review](references/author-review.md). Hand off any proposed implementation with its exact evidence and scope.
