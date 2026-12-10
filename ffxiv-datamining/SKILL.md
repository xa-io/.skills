---
name: ffxiv-datamining
description: Index and research FFXIV client files, sheets and IDs, localized text, UI addons, executable strings and signatures; look up evidence, audit coverage, spot-check findings, and compare game updates against versioned baselines. Use for game-data research supporting development, not plugin builds or deployment.
---

# FFXIV Datamining

Maintain a durable, searchable game-data library that answers development questions with exact file, row, version, and binary evidence. Inventory the entire selected installation, then progressively decode and link its contents. A complete file inventory is not a complete semantic understanding of the game.

## Start with the existing index

Use the user's research location when supplied. Otherwise look for an existing corpus in the current research workspace before initializing one. For a new corpus, use `<workspace-root>/research/ffxiv-datamining` or another persistent location with space for captures, exports, indexes, research utilities, and large temporary outputs. Keep the corpus outside the installed skill and game installation. Discover the game installation from the user’s supplied path or local launcher or platform configuration, then verify the actual path and versions.

Read the corpus overview, source manifests, coverage, and relevant index partitions first. Search exact names, IDs, virtual paths, text, aliases, and signature targets. For a narrow lookup, inspect only evidence needed to answer it; do not launch a full scan. If the index is absent, answer from a bounded source investigation and record the new evidence when within scope. Never imply that installing or editing this skill initializes or scans the corpus.

Select the mode from the request; a bare invocation should inspect index status and report available coverage and useful next work. Modes are natural-language workflows, not preinstalled CLI commands:

| Mode | Outcome | Read |
| --- | --- | --- |
| Lookup | Exact data and provenance for a name, ID, addon, text, file, or function | [Index contract](references/index-contract.md) |
| Inventory / full review | All physical files and archive entries accounted for; resumable decoding and research queue | [Review workflows](references/workflows.md) and index contract |
| Update / compare | Exact old/new snapshots, structural and semantic deltas, stale findings identified | Review workflows and index contract |
| Spot-check / check all | Evidence checks with explicit selection, failures, gaps, and coverage | Review workflows |
| Signatures / strings | Version-bound candidates and validated byte-to-target relationships | [Native evidence](references/native-evidence.md) |
| Source/tool research | Choose compatible extractors, schemas, or upstream reference data | [Sources](references/sources.md) |

## Evidence rules

- Keep installed-client extraction, upstream exports, symbol/schema annotations, inference, and runtime observations distinct. Bind every finding to a source snapshot and evidence location; a label or unique byte match alone does not prove behavior.
- Preserve raw bytes and stable identities alongside readable output. Localized labels are searchable aliases, never primary keys. Retain unknown hashes, opaque formats, decode failures, and unresolved relationships in the index.
- Separate inventory, extraction, interpretation, static validation, and runtime validation. Report their coverage independently. Do not call a sample, one archive, CSV export, or all known paths a full game review.
- Client data cannot establish hidden server rules. A recovered profanity dictionary, for example, does not establish all free-company naming restrictions. Preserve distinct message IDs even when text repeats, and distinguish name, tag, rank, local format, and server-returned errors.
- Keep research read-only toward the installation and running game. Write exports and reports to the corpus; do not patch/inject, launch game actions, build/reload plugins, or publish extracted assets as part of mining. Runtime checks require a separately authorized workflow.
- Record missing tools and incompatible formats explicitly. Choose suitable available tools; do not pretend that this skill ships an extractor, signature validator, or universal test runner. Implement corpus-local helpers only when required by the invoked research task, and verify their output against raw evidence.

## Deliver the useful result

Return the requested facts or changes first, with links to local evidence and exact IDs/versions. For broad work also update the corpus overview, glossary, coverage ledger, and resume checkpoint. State unresolved areas and what was actually checked. Preserve immutable completed snapshots; leave interrupted or partial work visibly incomplete. Use one physical source line per Markdown prose paragraph and list-item paragraph.

Example requests: `$ffxiv-datamining find every FC naming error and its message ID`; `$ffxiv-datamining inventory the installed game and begin a resumable full review`; `$ffxiv-datamining compare this update with the previous baseline`; `$ffxiv-datamining spot-check Item, addon mappings, and affected signatures`; `$ffxiv-datamining check all indexed findings for stale or missing evidence`.
