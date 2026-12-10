#!/usr/bin/env python3
"""Read-only, byte-based manual website upload inventory; never contacts a server."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


def inventory(root: Path) -> dict[str, dict]:
    if not root.is_dir():
        raise ValueError(f"not an existing directory: {root}")
    records = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError(f"stage/baseline must contain regular files, not links: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"not a regular file: {path}")
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
                size += len(block)
        relative = path.relative_to(root).as_posix()
        records[relative] = {"path": relative, "bytes": size, "sha256": digest.hexdigest()}
    return records


def render_tree(paths: list[str], remote_root: str) -> str:
    nodes: dict = {}
    for path in paths:
        current = nodes
        parts = path.split("/")
        for part in parts[:-1]:
            current = current.setdefault(part, {})
        current[parts[-1]] = None
    lines = [remote_root]

    def append_children(children: dict, prefix: str) -> None:
        ordered = sorted(children, key=lambda key: (children[key] is None, key))
        for index, name in enumerate(ordered):
            last = index == len(ordered) - 1
            value = children[name]
            lines.append(prefix + ("`-- " if last else "|-- ") + name + ("/" if value is not None else ""))
            if value is not None:
                append_children(value, prefix + ("    " if last else "|   "))

    append_children(nodes, "")
    return "\n".join(lines)


def compare(stage: Path, baseline: Path | None = None, *, baseline_kind: str | None = None,
            baseline_label: str | None = None, remote_root: str = "/") -> dict:
    if baseline is None and (baseline_kind or baseline_label):
        raise ValueError("baseline metadata requires --baseline")
    if baseline is not None and (baseline_kind not in {"local-stage", "published-snapshot"} or not baseline_label or not baseline_label.strip()):
        raise ValueError("a baseline requires its kind and a nonempty provenance label")
    if not remote_root.startswith("/") or "\\" in remote_root or ".." in remote_root.split("/"):
        raise ValueError("remote root must be an absolute URL-style document-root path")
    remote_root = remote_root.rstrip("/") + "/"
    stage = stage.resolve()
    if baseline is not None:
        baseline = baseline.resolve()
        if stage == baseline or stage in baseline.parents or baseline in stage.parents:
            raise ValueError("stage and baseline must be separate, non-overlapping directories")
    current = inventory(stage)
    previous = inventory(baseline) if baseline is not None else {}
    uploads = []
    for path, record in current.items():
        old = previous.get(path)
        if old is None or old["sha256"] != record["sha256"]:
            change = "uncompared" if baseline is None else "added" if old is None else "changed"
            uploads.append({**record, "change": change})
    removed = [previous[path] for path in sorted(previous.keys() - current.keys())]
    if baseline is None:
        scope = "full-stage"
        note = "No comparison baseline is available; the remote difference is unknown."
    elif baseline_kind == "local-stage":
        scope = "changed-only"
        note = "Changed-only upload assumes this local baseline is already published; publication is unverified. Otherwise use the full staged inventory."
    else:
        scope = "changed-only"
        note = "Compared with the caller-identified published snapshot; this tool did not verify the server or publication evidence."
    return {
        "schema_version": 1,
        "stage_root": str(stage),
        "remote_root": remote_root,
        "baseline": None if baseline is None else {
            "root": str(baseline), "kind": baseline_kind, "label": baseline_label.strip(),
            "file_count": len(previous),
        },
        "upload_scope": scope,
        "baseline_note": note,
        "counts": {"stage_files": len(current), "upload_files": len(uploads),
                   "unchanged_files": len(current) - len(uploads), "baseline_only_files": len(removed)},
        "uploads": uploads,
        "upload_tree": render_tree([record["path"] for record in uploads], remote_root),
        "stage_files": list(current.values()),
        "full_stage_tree": render_tree(list(current), remote_root),
        "remote_deletions": {
            "status": "not-performed",
            "baseline_only_files": removed,
            "note": "Baseline-only paths are comparison findings, not instructions to delete remote files. The remote state was not inspected.",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--baseline-kind", choices=("local-stage", "published-snapshot"))
    parser.add_argument("--baseline-label")
    parser.add_argument("--remote-root", default="/", help="Destination document root; defaults to the wiki subdomain root")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = compare(args.stage, args.baseline, baseline_kind=args.baseline_kind,
                         baseline_label=args.baseline_label, remote_root=args.remote_root)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Local source: {result['stage_root']}")
        print(f"Upload scope: {result['upload_scope']}")
        print(result["baseline_note"])
        print(result["upload_tree"])
        print(f"Upload files: {result['counts']['upload_files']}; full stage: {result['counts']['stage_files']}")
        print("Remote deletions: not performed.")
        for record in result["remote_deletions"]["baseline_only_files"]:
            print(f"Baseline-only path (review before deletion): {record['path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
