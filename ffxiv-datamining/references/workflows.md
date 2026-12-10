# Review, update, and verification workflows

## Inventory and full review

1. Identify the selected installation, regions/languages, component versions, existing corpus, and available tools. Capture source identities before processing. Keep boot, game, expansions, archives, and executable modules distinguishable; exclude mutable personal configuration from game-content conclusions.
2. Enumerate every physical file in the selected scope, then all entries from each SqPack index, reconciling index/index2 references and deduplicating shared payloads without losing entry identities. Inventory empty entries and unsupported types too. Record inaccessible or changing files. Recheck source versions/hashes after long runs to detect an update during capture.
3. Create a work queue from inventory, with stable work-unit IDs and explicit dispositions. Partition by archive, sheet/page/language, asset family, or executable section. Save atomic checkpoints after each bounded unit; record tool/config hashes and output hashes so interrupted work can resume without silently reusing incompatible results.
4. Extract and parse every supported family; record unsupported and failed units for follow-up. Validate decompression, bounds, row counts, and representative raw-to-decoded values before scaling. Keep raw output when a parser fails. Never discard unknown entries to make totals look complete.
5. Build typed records and relationships, then glossary/navigation and the search index. Prioritize development-useful discoveries while retaining a queue for all other families. Review unresolved paths, unknown columns, dangling references, parse failures, and unexplored binary regions explicitly.
6. Reconcile totals and source consistency. Produce a report and resume state listing completed scope and remaining work. Mark a snapshot complete only for its declared extraction scope; semantic review and runtime validation have separate status. Never silently promote a partial scan to the comparison baseline.

Cover these families as present; absence and unavailable decoders are findings:

| Family | Review targets |
| --- | --- |
| Installation/package | Version files, executables/libraries, boot resources, all expansion/repository archives, standalone assets and configuration defaults |
| Structured game data | `root.exl`, EXH/EXD sheets, every row/subrow/language, schemas and references; Item, Action, Status, quests, territories/maps, jobs, crafting, gathering, NPCs, achievements, currencies and other enumerated sheets |
| Text/localization | Addon and LogMessage text, descriptions, quest/dialogue strings, help/error messages, name/profanity dictionaries, SeString payloads and language differences |
| UI | ULD layouts/components, icons, textures, fonts, addon identifiers, available scripts and native references |
| Visual/world | Models, materials, shaders, textures, skeletons, animations, VFX, maps, terrain, collision, housing and layout/resource dependencies |
| Audio/media | Sound/music containers, cues, metadata, referenced streams and movie assets |
| Scripts/other | Lua or other bytecode, tables, dictionaries, embedded resources, unknown and newly introduced formats |
| Native code | PE sections/imports/exports, RTTI/vtables where available, embedded strings/path references, data consumers, functions and signature candidates |

For packed paths, use verified hash algorithms and retain ambiguity; a list of known paths is not an archive inventory. Check actual bytecode/format versions. Preserve EXD SeString payload bytes rather than decoding whole binary fields as ordinary UTF-8. Runtime addon nodes and callbacks may be dynamic: static resources do not prove their current runtime layout.

## Update comparison

Select exact old and new source snapshots and describe their comparability. If no old baseline exists, establish the current one and explicitly report that a historical delta cannot be proven. Do not substitute an upstream export for missing installed bytes without labeling the comparison accordingly.

Compare file and archive inventories first, then decoded content using stable IDs. Distinguish added/removed/modified/unchanged, renamed or moved candidates, packaging-only changes, schema/type/layout changes, text/payload changes, relationship changes, and extraction-tool differences. Do not infer a deletion when new extraction failed or a language was not captured. Avoid ordinal CSV-line comparisons when row IDs or subrows exist.

Record extractor/schema differences. Where possible, reprocess both raw snapshots with the same compatible toolchain to isolate game changes; otherwise label tool-caused uncertainty. Never overwrite historical raw evidence or rewrite old interpretations without a version trail.

Invalidate derived findings whose source bytes, schema, or dependencies changed. Recheck affected signatures against the new executable and prioritize changed addon/text/item relationships. A previous patch's valid signature is stale until revalidated. Publish a local impact report with exact IDs and evidence, counts by category, unresolved gaps, and the proposed next baseline. Advance the active baseline only after scope reconciliation succeeds; keep incomplete candidates explicitly separate.

## Spot-check and check all

Choose checks appropriate to the request; report each selection rule and denominator. A spot check should include requested records, changed/high-impact findings, previous failures, and a deterministic sample with recorded seed where sampling helps. `Check all` means every indexed entity applicable to the specified check, not proof that every possible game fact has been discovered.

Useful checks include source/artifact hash integrity; inventory-to-output reconciliation; raw row/text round-trips; missing language/page detection; schema compatibility; reference target existence; SeString payload preservation; glossary/search links; signature match count and target validation; and dependency freshness. Distinguish legitimate optional/sentinel references from corruption using schema evidence. Compare to an independent parser or hand-inspected raw slice when parser correctness is in doubt.

Save per-check ID, entity/snapshot, method/tool version, expected/observed result, evidence, timestamp, and outcome (`passed`, `failed`, `blocked`, `skipped`, `not_applicable`). Summaries include selected/executed counts and every unexecuted reason. Stop retrying an unchanged failing unit after a bounded diagnostic attempt, preserve the failure, and continue independent work. Do not turn static checks into live-client acceptance.
