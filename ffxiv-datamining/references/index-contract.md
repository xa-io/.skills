# Persistent index contract

## Organization

Use partitioned UTF-8 JSONL as portable canonical records, with raw artifacts addressed by SHA-256. Add a rebuildable SQLite database with indexes and full-text search when the volume warrants it; do not make a giant Markdown document the only database. Generated Markdown supplies the human glossary and navigation. Evolve schemas with explicit versions and migration records rather than silently changing field meanings.

```text
<corpus-root>/
  INDEX.md                         Entry points, active snapshots, freshness, coverage
  glossary/                        Generated domain and alphabetical navigation
  sources/<source-id>.json          Installation or upstream source identity
  snapshots/<snapshot-id>/
    manifest.json                  Version, hashes, tools, schema, scope, state
    inventory/                     Physical files and SqPack entries
    records/                       Sheets, text, addons, assets, scripts, native findings
    relationships.jsonl            Typed links with evidence
    coverage.json                  Counts and dispositions by domain
  artifacts/sha256/<hash>           Raw evidence and decoded artifacts
  comparisons/<old>--<new>/         Machine deltas and readable impact report
  runs/<run-id>/                    Logs, check results, work queue, resume checkpoint
  search/                          Rebuildable SQLite/search exports
```

Paths are a recommended initial layout, not permission to reorganize an established corpus without need. Never create empty scaffolding and describe it as discovered data. Copy existing research into the corpus only with provenance and verified hashes; leave its original evidence intact.

## Required record semantics

Each record carries `schema_version`, `record_id`, `snapshot_id`, `kind`, `source_id`, `evidence_refs`, `status`, and applicable identity fields. Evidence references resolve to a hashed artifact plus row/subrow, byte range, archive locator, or disassembly location. Separate fact status (`observed`, `inferred`, `unresolved`, `contradicted`) from checks (`not_checked`, `passed`, `failed`, `stale`, `not_applicable`). Use null plus a reason for unavailable fields, never invented values.

| Entity | Identity and essential fields |
| --- | --- |
| Source/snapshot | Region, language set, installation root or upstream URL, exact client/boot/component versions, capture UTC, executable and index hashes, repository commit/tag if applicable, extractor/schema versions and hashes, scope, completion state |
| Physical file | Relative path, size, SHA-256, category, parse disposition; mtime may aid discovery but is not content identity |
| SqPack entry | Expansion/repository, archive and index identity, index/index2 locator, stored path hashes, dat number/offset, type, sizes, raw/decompressed hashes, recovered path plus recovery evidence |
| Sheet | Name, EXH hash, column types/offsets, pages, languages, row/subrow structure, schema source and compatibility |
| Sheet row | Sheet name, row ID, subrow ID where present, language, raw field values, interpreted fields, exact column identity, source page/offset |
| Text | Sheet/row/subrow/column or file/offset, language, raw SeString bytes or artifact reference, plain/rendered forms, payload tokens, decoding status and search aliases |
| Addon/UI | Addon name/ID when known, ULD/resources, node/component/event references, text/texture links, inferred versus proven runtime mappings |
| Asset | Virtual path or unresolved archive identity, type, format/version, hashes, parsed metadata and dependency references |
| Script | Path/entry identity, format/VM version, constants, raw bytecode, available disassembly, references and inferred functions |
| Native finding | Module hash, section/RVA, byte range, strings/xrefs or function evidence, external label provenance, candidate signatures and validation history |
| Relationship | Typed source/target record IDs, version scope, evidence, confidence/reason; unresolved target IDs retained |
| Glossary term | Canonical identity, aliases/localized names, concise meaning, domain, related entities, evidence and freshness |

Use stable conceptual keys within a source lineage (such as sheet/row/subrow/language), with separate snapshot-specific record IDs. Do not merge regions or versions by matching display names or numeric IDs alone. Preserve tombstones for removed records and retain old interpretations with superseding evidence.

## Coverage and discoverability

Track each domain through `inventoried`, `extracted`, `parsed`, `interpreted`, and `validated` counts using a declared denominator at each stage. Record `unknown`, `unsupported`, `failed`, `deferred`, and `not_applicable` dispositions with reasons. Avoid summing sheet rows, physical files, and archive entries into one misleading percentage. Path recovery coverage is separate from archive-entry coverage; hash collisions and unresolved paths remain visible.

Index both physical and virtual paths, archive hashes, sheet/row/subrow IDs, localized names, plain text and payload-aware text, addon names, function labels, signature bytes, and glossary aliases. Search results must resolve back to exact snapshot evidence. Record the search index's build snapshot and schema; regenerate it when stale.

Cross-link development-relevant concepts: Item to icon/model/action references; addon to ULD, text, scripts, and native consumers; message ID to exact localized text and observed callsites; native function to strings, assets, sheets, and validated signatures. Numeric equality is only a candidate relationship until supported by schema or consumer evidence.
