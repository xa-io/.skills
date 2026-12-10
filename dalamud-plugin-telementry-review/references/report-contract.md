# Review records

Keep the user-facing summary brief and make the supporting analysis inspectable on disk. Write only artifacts with real findings; do not generate empty scaffolding that implies completed work. Use unwrapped Markdown paragraphs and list items.

## Per-capture files

- `evidence/results.json`: structured viewer records for each reviewed or discovered build. See the schema below.
- `00 Findings.md` when useful as a narrative record: plugin and owner/publisher attribution, exact versions/commits/packages inspected, compact findings, destination summary, optionality, binary/source coverage, unresolved gaps, and evidence links.
- `evidence/capture.json`: acquisition provenance, package/source association, SHA-256 values, assembly identities, tools/options, coverage, diagnostics, and limitations. Retain initial acquisition facts when analysis metadata is added.
- `evidence/outgoing-paths.csv`: one row per independent send path, linked to the payload evidence and source/IL locations. Recommended columns: `path_id`, `plugin`, `category`, `trigger`, `preconditions`, `protocol`, `destination`, `route`, `default_state`, `control`, `control_result`, `guard_evidence`, `payload_evidence`, `artifact_sha256`, `source_commit`, `locator`, `limitations`.
- `evidence/payload-fields.csv`: one row per explicit wire field, header, query value, path value, or attachment/container. Recommended columns: `path_id`, `wire_location`, `wire_name`, `value_type`, `semantic_source`, `transformation`, `persistence_or_linkage`, `inclusion_conditions`, `source_locator`, `dll_locator`, `verification_level`. Do not label locally read-but-unsent values as payload fields; record those separately in findings when relevant.
- `evidence/binary-source-coverage.csv`: when binary artifacts are available, record artifact and source-document/type mappings, checksum results when available, generated-versus-authored classification, unresolved mappings, and scan diagnostics. Preserve focused IL/decompilation/checksum output as appropriate to substantiate conclusions. If no binary is available, record that gap in the findings and capture manifest instead of creating a placeholder coverage file.

Use explicit values such as `not available`, `not inspected`, or `unresolved` instead of silently empty evidence cells. Evidence levels should distinguish source-only, DLL-static, derived formula check, and independently supplied runtime observations. Runtime observations are outside the default static review and must not be implied by a request serializer or successful scanner.

## Delivery and privacy assessment

| Label | Apply when |
|---|---|
| Outbound flagged | Plugin code sends scoped data to an external service or a configurable peer endpoint whose reach can extend beyond the LAN. Include opt-in sharing, manual report links carrying diagnostic query strings, and eligible auth or licensing data. State when the configured default is loopback. |
| LAN only | A verified send stays within the local network, such as link-scoped multicast or LAN broadcast. Record the group or peer address, port, and properties that establish scope. |
| Local flagged | Meaningful data is saved, copied, exported, handed off via local IPC, or sent to a fixed loopback endpoint. Show the concrete local destination. |
| Pass | No scoped collection or send was found within the inspected build and no material unresolved path requires qualification. |
| Unresolved | A result is unverified because material code is missing or opaque, acquisition failed, or analysis is incomplete. A confirmed delivery flag can appear beside a coverage gap. |

Delivery flags are independent. Classify each path once using its actual destination scope. A build can have multiple paths and flags. The Telemetry filter is reserved for automatic or opt-in reporting of analytics, usage, crashes or statistics. Routine downloads, ordinary preference saves, generic inventory information, and unrelated review findings stay outside the visible report. Record other meaningful feature sharing with its purpose.

Distinguish a multicast group from a server, and observable source IP from an IP field in the request. A LAN receiver may see a local source address as transport metadata. If a relay or coordinator gets an explicit endpoint in the payload, name that field and identify whose address it contains. Describe loopback behavior and conditional remote behavior for configurable endpoints.

For a concern question, give the practical severity and its conditions. Example: opt-in LAN multicast on a trusted home network is a low privacy concern. If HMAC protects plaintext JSON, someone who can capture those LAN packets can read names and progress without the group key. Encryption would reduce exposure on shared networks. Treat it as optional hardening when justified and, if discussing AES-GCM alongside existing HMAC, use a separately derived key and unique nonces. Keep verified behavior separate from proposed changes.

## Structured viewer input

`evidence/results.json` is a nonempty JSON array. Give every build its own object with `plugin` (stable internal ID), optional `display_name`, `publisher`, `version`, `channel`, `status` (`flagged`, `pass`, or `unresolved`), `gap` (empty or a concrete limitation), and `findings` (array). Include package and artifact provenance in the capture and evidence. Use `report_title` in `evidence/capture.json` to name the page and catalog entry.

Each finding has `title`, `delivery` (`outbound`, `lan`, `local`, `local-ipc`, or `loopback`), `kind` (for example `Automatic telemetry`, `Opt-in telemetry`, `Feature sharing`, `User-initiated report`, or `Local collection`), `destination` (semicolon-separated endpoint descriptions for the website), `fields` (array of two-element name and explanation arrays), `ip` (transport metadata and any explicit address field), `control` (trigger, default, prerequisites and effective guard), and `evidence` (relative capture paths). Use optional `payload` for additional detail and `assessment` for practical privacy implications. List explicit field names, type or value shape, and transformations such as full or truncated CID or a salted hash. Keep actual credentials and identifiers out of the report.

## Offline report website

Run `python -B "<skill-root>/scripts/build_site.py"` after a review. The default root is `./telemetry-reviews`. The generator discovers direct capture folders and owner/repository/capture folders, each with `evidence/capture.json`. A structured capture renders from `evidence/results.json` to its own `viewer.html`. Legacy captures with `00 Findings.md` continue to render through the original viewer. Keep related evidence beside the report so links resolve. Use `--root` for another review library.

Verify the catalog link, row identity and channel, delivery filters, counts, and dropdowns on desktop and narrow viewports. Within a mixed build, an active delivery filter should display the matching findings. Count unique plugins separately from builds, and derive delivery counts from the actual findings. External publication or redacted export requires its own request.

## Optionality vocabulary

| Result | Meaning |
|---|---|
| Automatic; no control found in inspected paths | A normal-use trigger reaches the send path and no effective user switch was identified within stated coverage. |
| Optional; enabled by default | A verified guard permits the path by default and can disable it. |
| Optional; disabled by default | A verified guard prevents the path until enabled. |
| Feature-triggered | Sharing follows a specific feature action/session; identify whether that feature itself starts automatically. |
| Control bypassed on this path | A setting exists but the demonstrated uploader does not honor it; specify the affected path and version. |
| Control partially effective | The setting gates some paths or future batches while another demonstrated path/queue behavior continues; explain the distinction. |
| Unverified | A claimed setting or source-to-binary relationship could not be established. |

Avoid a universal `opt-out works` conclusion from a UI checkbox or one guarded call. State whether disabling stops future collection, queuing, upload, or only a particular destination. Do not promise cancellation of already transmitted/in-flight requests unless supported.

## Batch inventory and summary

For multiple repositories, save a timestamped batch summary in the selected review library (default `./telemetry-reviews`) linking every capture and listing plugin, owner/publisher, inspected version, review status, and material gaps. Treat inaccessible plugins as unreviewed rather than omitted or cleared. A combined destination total must deduplicate hosts and preserve the difference between hostnames, services, operators, and physical infrastructure.

In chat, lead with the viewer and the result relevant to the request. For a single plugin, give the data, destination, trigger and controls in a short summary. For a feed, give the scope and delivery counts. Include material limitations and make them visible in the viewer.
