# Output contract

The status helper emits a JSON object with `status`, `sha256`, `size_bytes`, `assembly_identity`, and `metadata_status`. When a trusted digest was supplied, `expected_sha256` records it and status is `matches-expected` or `differs-from-expected`. Without a reference digest, status is `observed`. A missing or non-file path leaves the digest and metadata empty.

The comparison helper emits `comparison_status` and nested `reference` and `candidate` status objects. Comparison returns `same-bytes`, `different-bytes`, or `incomplete`. Assembly identity includes name, version, culture, and public key token when present. Identity is file metadata and does not authenticate origin. An unreadable or unsupported assembly can still have a valid file digest.

Preserve acquisition provenance outside the tool output. Label the reference as trusted only when independently established and keep path, account, configuration, or other local evidence out of shared reports.
