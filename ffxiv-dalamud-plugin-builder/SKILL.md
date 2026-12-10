---
name: ffxiv-dalamud-plugin-builder
description: Build, maintain, debug and package Dalamud plugins using the selected project's framework version, build instructions, and verification workflow.
---

# FFXIV Dalamud plugin builder

Resolve the plugin checkout, the requested behavior, and the authorized stage. Read its project instructions, manifest, project file, dependency pins, and existing build launcher. Check the Git worktree before editing. Respect any maintainer-owned build or live-client restrictions, including builds triggered through tests or project references.

Use the [plugin workflow](references/plugin-workflow.md) to plan the change, review the implementation, and record evidence. Follow the plugin's established service registration, configuration migration, command, UI and disposal patterns. Verify API usage against the actual framework version. For compatibility work, consult the [framework update review](../check-dalamud-updates/SKILL.md).

Use the project's documented entry point for an authorized build. Record the configuration, output path and resulting artifact identity. Check the manifest, dependencies and archive layout before describing a package as installable. For authorized live testing, verify which artifact the client loaded and test the requested feature through its normal entry point. Report source checks, build results, live observations and publication status individually.
