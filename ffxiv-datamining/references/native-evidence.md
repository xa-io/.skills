# Executable strings and signatures

Bind analysis to exact on-disk executable/module SHA-256, client version, architecture, image base, section layout, and tool versions. Store RVAs as the stable address convention; label file offsets and VAs separately. Record rebasing when using a runtime address or external database.

Begin with the existing module inventory, PE headers, sections, imports/exports and offset-bearing string index before producing new disassembly. Follow relevant strings, imports and cross-references to the smallest code region that can answer the question; expand when callers, branches, data flow or coverage remain unresolved. Manually reuse disassembly or decoded output only for matching input hashes, tool/version, architecture and relevant options with verified output identity. Retain the complete generated artifact and display bounded excerpts with exact locators. A narrow lookup may stop when its claims are supported or its missing evidence is explicit; broad inventory and declared signature-scan scopes remain exhaustive.

## Strings and consumers

Extract supported string encodings with byte offsets, section/RVA, decoding policy, and references. Include paths, addon names, sheet names, messages, imports, RTTI and other useful labels. A literal match demonstrates presence, not use. Locate code/data cross-references and trace enough of the consumer to support a specific claim. Distinguish executable code from embedded data and unreachable or unverified references.

Use version-matched FFXIVClientStructs definitions, generated signatures, and symbol databases as leads. Record their repository commits and declared game version, then verify labels and calling/data conventions against the selected binary. A familiar method name or matching data.yml version is not sufficient evidence on its own.

## Signature record and validation

For each candidate store module/hash, target identity and claimed purpose, origin, RVA/section, exact source bytes, wildcard pattern and syntax, scan scope, expected/actual match count, decoding/relative-address rule, resolved target, instruction context, relevant callsites/xrefs, dependencies, and validation history. Document why each wildcard is needed; do not wildcard away all discriminating structure.

Validate candidates in this order:

1. Confirm captured bytes against the hashed module and ensure the pattern represents the intended code/data region. Reject malformed or overly broad patterns.
2. Scan the entire declared module/section scope and retain every hit. Zero hits is a failure; multiple hits remain ambiguous unless explicit supported disambiguation resolves the intended target.
3. Decode instructions and any RIP-relative displacement, call target, pointer indirection, or address adjustment using the correct instruction length and signedness. Check target bounds and section characteristics.
4. Verify semantic binding with function boundaries where available, call/data flow, strings, sheet/addon consumers, or independent symbols. Record unresolved ABI, structure layout, and ownership assumptions.
5. Revalidate on each new binary and, where old snapshots exist, assess stability across them. Keep separate results per version; never claim future patch compatibility.

Use status `candidate`, `unique_match`, `statically_bound`, `runtime_confirmed`, `ambiguous`, `invalid`, or `stale`, with evidence explaining transitions. `Runtime_confirmed` requires an actual authorized observation on that exact version; do not execute candidates merely to finish a mining task. A `unique_match` is not ready-to-use behavioral proof.

Generate candidates broadly where evidence supports them, but retain a coverage denominator: modules/sections analyzed, strings extracted/xref-reviewed, functions identified, candidates generated, targets statically bound, and unresolved regions. Do not promise a signature for every function or manufacture signatures for sheet rows. Prefer useful code consumers and stable data-access sites, with links back to indexed game concepts.
