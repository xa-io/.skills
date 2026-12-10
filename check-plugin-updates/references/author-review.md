# Author and distribution source review

Use [the snapshot helper](../scripts/author_snapshot.py) when an author or feed review needs repeatable source collection. The owner and private output directory are explicit. Supply any authorised existing local private snapshots outside the shared skill directory. The helper collects public GitHub repositories, includes forks and archived candidates when the requested listing returns them, and reports collection gaps.

## Scope and baseline

- Select the reviewed framework evidence and record its review ID, observation time, release, and evidence hashes when available. Apply [the freshness contract](freshness-and-handoff.md).
- Record each discovery input, each excluded repository and its reason, and unavailable or source-less distribution entries. Validate feed attribution against the requested owner before collecting a repository.
- Map repository names to verified earlier source directories in a local JSON file. Record the original commit separately when known. A file inventory delta alone cannot establish an upstream commit range.

## Review and delivery

Map source and dependency changes to actual production inputs, including linked source and unresolved package or submodule dependencies. Assign `required`, `not-required`, or `undetermined` to each reviewed plugin. Support a decision with commit-relative file or symbol references and distinguish source assessment from build and runtime verification.

Use a per-plugin report and a coverage matrix. Include inaccessible source, unknown baseline, exclusions, and disabled or archived components explicitly. Keep raw inventories and local paths with private evidence. Share the report or package only when the user authorizes delivery.
