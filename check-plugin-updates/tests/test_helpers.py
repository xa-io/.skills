import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import author_snapshot as snapshot
import resolve_findings as findings


class FindingsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "Plugin Checklist").mkdir()
        (self.root / "Latest.md").write_text("[manifest](review-manifest.json)\n\n[check](checklist.json)\n", encoding="utf-8")
        (self.root / "Plugin Checklist/Current.md").write_text("[check](../checklist.json)\n", encoding="utf-8")
        (self.root / "Plugin.md").write_text("report", encoding="utf-8")
        self.checklist = self.root / "checklist.json"
        self.now = datetime(2026, 1, 10, tzinfo=timezone.utc)
        self.write_checklist([{"name": "Example Plugin", "aliases": ["XP"], "report_path": "Plugin.md"}])

    def write_checklist(self, rows, review_id="example"):
        self.checklist.write_text(json.dumps({"review_id": review_id, "plugins": rows}), encoding="utf-8")

    def manifest(self, age):
        (self.root / "review-manifest.json").write_text(json.dumps({
            "review_id": "example",
            "checked_at": (self.now - timedelta(hours=age)).isoformat(),
            "endpoint": {"ref": "1.2.3"},
        }), encoding="utf-8")

    def test_alias_and_exact_24_hour_boundary(self):
        self.manifest(24)
        result = findings.resolve(self.root, "XP", self.now)
        self.assertFalse(result["confirmation_required"])
        self.assertEqual(result["project"], "Example Plugin")
        self.assertEqual(Path(result["report"]), self.root / "Plugin.md")

    def test_stale_and_future_findings_require_confirmation(self):
        for age in (24.001, -1):
            with self.subTest(age=age):
                self.manifest(age)
                (self.root / "review-manifest.json").touch()
                self.assertTrue(findings.resolve(self.root, now=self.now)["confirmation_required"])

    def test_ambiguous_alias_rejected(self):
        self.manifest(1)
        self.write_checklist([
            {"name": "First Plugin", "aliases": ["XP"], "report_path": "Plugin.md"},
            {"name": "Second Plugin", "aliases": ["XP"], "report_path": "Plugin.md"},
        ])
        with self.assertRaisesRegex(ValueError, "no unique assessment"):
            findings.resolve(self.root, "XP", self.now)

    def test_missing_assessment_does_not_fall_back_to_stray_report(self):
        self.manifest(1)
        self.write_checklist([])
        with self.assertRaisesRegex(ValueError, "no unique assessment"):
            findings.resolve(self.root, "Example Plugin", self.now)

    def test_disagreeing_pointer_rejected(self):
        self.manifest(1)
        (self.root / "other-checklist.json").write_text("{}", encoding="utf-8")
        (self.root / "Plugin Checklist/Current.md").write_text("[check](../other-checklist.json)\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "pointers disagree"):
            findings.resolve(self.root, now=self.now)

    def test_review_id_mismatch_rejected(self):
        self.manifest(1)
        self.write_checklist([], review_id="different")
        with self.assertRaisesRegex(ValueError, "review IDs disagree"):
            findings.resolve(self.root, now=self.now)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_inventory_preserves_baseline_and_ignored_build_output(self):
        source = self.root / "source"
        (source / "xapr").mkdir(parents=True)
        (source / "bin").mkdir()
        (source / "xapr/Fixture.cs").write_text("old", encoding="utf-8")
        (source / "bin/Generated.cs").write_text("ignore", encoding="utf-8")
        old = snapshot.inventory(source)
        (source / "xapr/Fixture.cs").write_text("new", encoding="utf-8")
        (source / "Added.cs").write_text("new", encoding="utf-8")
        delta = snapshot.compare(old, snapshot.inventory(source))
        self.assertEqual(delta, {"added": ["Added.cs"], "deleted": [], "modified": ["xapr/Fixture.cs"]})
        self.assertEqual(len(old), 1)

    def test_owner_listing_and_feed_merge_with_exclusions(self):
        owner_listing = [
            {"html_url": "https://github.com/example-owner/Included"},
            {"html_url": "https://github.com/example-owner/Excluded"},
        ]
        feed_data = [
            {"SourceRepoUrl": "https://github.com/Example-Owner/included.git"},
            {"RepoUrl": "https://github.com/example-owner/FeedOnly"},
            {"RepoUrl": "https://github.com/another-owner/Unrelated"},
            {"RepoUrl": "https://github.com/example-owner/Excluded"},
        ]
        with patch.object(snapshot, "get_json", side_effect=[owner_listing, feed_data]):
            result = snapshot.discover("example-owner", ["https://example.invalid/feed.json"], ["excluded"], ["Explicit"])

        rows = {row["name"]: row for row in result["selected"]}
        self.assertEqual(set(rows), {"Included", "FeedOnly", "Explicit"})
        self.assertEqual(rows["Included"]["discovery"], ["owner listing", "feed 1 SourceRepoUrl"])

    def test_feed_only_and_feed_failure(self):
        feed = "https://example.invalid/feed.json"
        with patch.object(snapshot, "get_json", side_effect=OSError) as mocked:
            result = snapshot.discover("example-owner", feeds=[feed], feed_only=True)
        mocked.assert_called_once_with(feed)
        self.assertFalse(result["owner_listing_checked"])
        self.assertEqual(result["feeds"], [{"input": 1, "error": "OSError"}])

    def test_non_github_feed_source_is_not_selected(self):
        with self.assertRaisesRegex(ValueError, "GitHub"):
            snapshot.repository_from_url("https://example.invalid/example-owner/Example", "example-owner")
        with self.assertRaisesRegex(ValueError, "owner"):
            snapshot.repository_from_url("https://github.com/another-owner/Example", "example-owner")

    def test_failed_download_preserves_existing_destination(self):
        sources = self.root / "sources"
        target = sources / "Example"
        target.mkdir(parents=True)
        marker = target / "fixture.txt"
        marker.write_text("keep", encoding="utf-8")
        with patch.object(snapshot, "git") as mocked:
            result = snapshot.collect({"name": "Example", "url": "https://github.com/example-owner/Example"}, sources, self.root / "evidence", {})
        mocked.assert_not_called()
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_snapshot_collects_hash_delta_and_exact_commit(self):
        sources = self.root / "sources"
        sources.mkdir()
        evidence = self.root / "evidence"
        baseline = self.root / "baseline"
        baseline.mkdir()
        (baseline / "Fixture.cs").write_text("old", encoding="utf-8")

        def git_call(*args):
            if args[0] == "clone":
                target = Path(args[-1])
                target.mkdir()
                (target / "Fixture.cs").write_text("new", encoding="utf-8")
                return ""
            if args[2] == "rev-parse":
                return "a" * 40
            return "160000 commit fake\tdependency"

        with patch.object(snapshot, "git", side_effect=git_call):
            result = snapshot.collect({"name": "Example", "url": "https://github.com/example-owner/Example"}, sources, evidence, {"example": baseline})
        self.assertEqual(result["status"], "downloaded")
        self.assertEqual(result["commit"], "a" * 40)
        self.assertEqual(result["delta_counts"], {"added": 0, "deleted": 0, "modified": 1})
        self.assertTrue((evidence / "Example-delta.json").is_file())


if __name__ == "__main__":
    unittest.main()
