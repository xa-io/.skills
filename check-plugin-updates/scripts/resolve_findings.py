"""Resolve a project from an explicitly supplied reviewed findings directory."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.parse import unquote


def linked(path, suffix):
    matches = [unquote(link) for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8-sig")) if unquote(link).endswith(suffix)]
    targets = list(dict.fromkeys((path.parent / link).resolve() for link in matches))
    if len(targets) != 1 or not targets[0].is_file():
        raise ValueError(f"Expected one readable {suffix} linked from {path}")
    return targets[0]


def normalize(name):
    return re.sub(r"[^a-z0-9]", "", name.casefold())


def resolve(root, project=None, now=None):
    latest = root / "Latest.md"
    manifest_path = linked(latest, "review-manifest.json")
    checklist_path = linked(latest, "checklist.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    checklist = json.loads(checklist_path.read_text(encoding="utf-8-sig"))
    current = root / "Plugin Checklist" / "Current.md"
    if checklist.get("review_id") != manifest.get("review_id"):
        raise ValueError("Manifest and checklist review IDs disagree")
    if linked(current, "checklist.json") != checklist_path:
        raise ValueError("Latest and Current checklist pointers disagree")

    observed = datetime.fromisoformat(manifest["checked_at"].replace("Z", "+00:00"))
    if observed.tzinfo is None:
        raise ValueError("checked_at must include a timezone")
    age = ((now or datetime.now(timezone.utc)) - observed).total_seconds() / 3600
    result = {
        "review_id": manifest["review_id"],
        "checked_at": manifest["checked_at"],
        "age_hours": round(age, 3),
        "confirmation_required": age > 24 or age < 0,
        "manifest": str(manifest_path),
        "checklist": str(checklist_path),
        "endpoint": manifest["endpoint"],
    }
    if project:
        normalized = normalize(project)
        rows = [
            row for row in checklist.get("plugins", [])
            if normalized and normalized in {normalize(name) for name in [row["name"], *row.get("aliases", [])]}
        ]
        if len(rows) != 1:
            raise ValueError(f"{project} has no unique assessment in the selected review")
        row = rows[0]
        report_path = row.get("report_path")
        report = (checklist_path.parent / report_path).resolve() if report_path else None
        if report is None or not report.is_file():
            raise ValueError(f"{row['name']} assessment does not reference an existing report")
        result.update(project=row["name"], report=str(report))
        if row.get("repository"):
            result["repository"] = str((checklist_path.parent / row["repository"]).resolve())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--project")
    args = parser.parse_args()
    print(json.dumps(resolve(args.root, args.project), indent=2))
