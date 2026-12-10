# Binary and source verification

Use this reference for the shipped-package portion of a telemetry review. Preserve target files as data; do not use `Assembly.Load`, reflection that loads the target, static constructors, plugin entry points, installer scripts, or a target-project build. Static PE/metadata readers do not need target code to execute.

## Inventory before reconstruction

Identify containers, PE/CLR headers, architecture, resources, dependencies, and managed/native boundaries before choosing a parser; filenames alone are insufficient. For version comparisons, compare artifact and metadata inventories before reconstructing changed code. Search extracted code-bearing trees with `rg -uu` when hidden or ignored content may matter, record deliberate exclusions, and inspect relevant bundled dependencies separately.

Preserve expensive extraction, metadata, IL, and decompilation output with the input SHA-256, tool/version, exact options, output identity, completion status, and diagnostics in the capture evidence. Reuse it only when those inputs match and the saved output remains complete and intact; a familiar directory name or plugin version is insufficient. Keep earlier captures unchanged.

Decompile selected types or methods to navigate a finding, then follow the complete relevant callers, conversions, guards, and transport path. This does not replace the full method-body coverage and source-correspondence accounting below. Show bounded excerpts with exact source lines or artifact-bound tokens/IL offsets, while retaining complete supporting output locally; display limits must not silently become scan limits. Broaden inspection when unresolved reflection, computed destinations, dependencies, or decompiler failures leave the claim unsupported.

## Artifact coverage

- Inventory each code-bearing artifact with relative path, SHA-256, format, assembly identity/MVID when available, and disposition: inspected, followed as a relevant dependency, third-party library with bounded review, native/opaque, or unavailable. Record how the selected package relates to a feed/release and source commit.
- Decode managed metadata and full method bodies. Record total methods, bodies examined, tool failures, unresolved dependencies, dynamic loading, reflection, P/Invoke, resources, and limitations. Successful process exit or valid JSON is not proof of complete coverage.
- Inspect high-value call chains manually: source of an identifier, DTO assignment, conversion, serializer behavior, transport call, and destination/enablement guard. Preserve the assembly hash, fully qualified method, metadata token, IL offsets, and relevant instructions for decisive claims. Tokens and offsets apply only to that artifact.
- Decompilation and string searches are navigation aids. A URL string does not prove a request executes; a field declaration does not prove it is serialized. Trace computed strings, request wrappers, serializers, embedded configuration, and dependent assemblies as necessary.
- Keep native/obfuscated/dynamically downloaded behavior explicitly unresolved when static tools cannot establish it. Do not upgrade a partial scan to an all-plugin negative finding.

## Determine whether `.cs` files are missing

1. Inspect PE debug entries for external or embedded portable PDBs and capture the available build identity, informational version, source revision, SourceLink mapping, document paths/checksum algorithms, and embedded source. No separate `.pdb` in the ZIP does not mean symbols are absent.
2. Resolve source paths against the matching repository commit and pinned submodules. Verify available document checksums using the recorded algorithm. If checkout bytes differ because of Git line-ending conversion, compare exact Git blob or pristine archive bytes; do not normalize arbitrary content until it passes.
3. Map compiled authored types and relevant methods to declarations, allowing multiple types per file, nested types, partial classes, linked files, source generators, conditional compilation, and dependency code. Normalize metadata conventions such as nested-type `+` versus `/` before comparing names.
4. Separate project-authored files, generated `obj`/assembly-attribute files, compiler state machines/closures, embedded dependencies, and genuinely unexplained code. A decompiler's one-file-per-type output is not the original file inventory. Recover embedded generated source into evidence when useful, preserving exact bytes/checksums.
5. Report counts and exceptions. `No missing handwritten files identified` requires an adequately covered artifact/source comparison; if symbols are unavailable, qualify a type/method-level comparison accordingly. Matching PDB documents demonstrates source correspondence, not that every compiled instruction came from those files or that a full build is reproducible. Check telemetry-relevant compiled behavior independently.

## Identifier transformations and server claims

Preserve integer widths, signedness, checked versus unchecked operations, byte order, encoding, truncation, hash algorithm, salt/key origin, and serialized representation. Evaluate a formula with synthetic values using integer arithmetic or an isolated analyst-authored reimplementation; never invoke the target method to obtain its result. Mark such checks as formula verification, not captured live traffic.

For an unsigned 64-bit value truncated to 32 bits, `low = original % 4294967296`. A candidate original is `low + upper32 * 4294967296`; the truncation itself does not reveal `upper32`. Repeated observations can support linking or correlation, but they do not alone establish a unique inverse. Additional known structure, another transmitted field, name/world mappings, or an external database may supply information; verify each claimed route instead of assuming all IDs are either recoverable or anonymous.

An unsigned truncation is not hashing or encryption. Hashing is not transport encryption and is not automatically anonymity. A random persistent installation ID can still link sessions without being a hardware fingerprint. Document linkage that the payload already enables even if full-ID recovery is unproven.

Public backend source may show storage, association, or reconstruction logic, but its mere existence does not prove the deployed service runs that commit. Absence of reconstruction code in the plugin cannot exclude private server code. Record those limits directly and do not query live receivers or attempt to identify real players to fill the gap.

## Reuse of existing research tools

Prior case-specific probes may guide a new analysis, but inspect their assumptions before reuse. Remove hardcoded plugin names, source roots, versions, expected counts, and CID-only filters from any generalized copy. Preserve original tools and captures. Verify any adapted tool's behavior on a controlled fixture and report its actual coverage; do not reuse an older report's conclusions or counters.
