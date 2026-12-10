from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import compare_upload_tree


class UploadTreeTests(unittest.TestCase):
    def test_byte_diff_includes_hidden_files_and_preserves_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline, stage = root / "previous", root / "stage"
            baseline.mkdir()
            stage.mkdir()
            for directory in (baseline, stage):
                (directory / "keep.md").write_bytes(b"same")
                (directory / "releases").mkdir()
            (baseline / ".htaccess").write_bytes(b"old")
            (stage / ".htaccess").write_bytes(b"new")
            (baseline / "retired.md").write_bytes(b"old report")
            (stage / "releases" / "report.md").write_bytes(b"advisory")
            before = {str(path): path.read_bytes() for path in root.rglob("*") if path.is_file()}
            result = compare_upload_tree.compare(stage, baseline, baseline_kind="local-stage", baseline_label="Unpublished previous stage")
            self.assertEqual(result["counts"], {"stage_files": 3, "upload_files": 2, "unchanged_files": 1, "baseline_only_files": 1})
            self.assertEqual({item["path"]: item["change"] for item in result["uploads"]}, {".htaccess": "changed", "releases/report.md": "added"})
            self.assertEqual(result["uploads"][0]["sha256"], hashlib.sha256(b"new").hexdigest())
            self.assertEqual(result["remote_deletions"]["status"], "not-performed")
            self.assertEqual(result["remote_deletions"]["baseline_only_files"][0]["path"], "retired.md")
            self.assertEqual(result["upload_tree"], "/\n|-- releases/\n|   `-- report.md\n`-- .htaccess")
            self.assertNotIn("keep.md", result["upload_tree"])
            self.assertIn("keep.md", result["full_stage_tree"])
            self.assertIn("publication is unverified", result["baseline_note"])
            self.assertEqual(before, {str(path): path.read_bytes() for path in root.rglob("*") if path.is_file()})

    def test_no_baseline_means_full_stage_not_added_to_server(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            (stage / "index.html").write_bytes(b"site")
            result = compare_upload_tree.compare(stage)
            self.assertIsNone(result["baseline"])
            self.assertEqual(result["upload_scope"], "full-stage")
            self.assertEqual(result["uploads"][0]["change"], "uncompared")
            self.assertEqual(result["upload_tree"], result["full_stage_tree"])
            self.assertEqual(result["remote_root"], "/")
            self.assertEqual(result["upload_tree"], "/\n`-- index.html")
            self.assertIn("remote difference is unknown", result["baseline_note"])
            nested = compare_upload_tree.compare(stage, remote_root="/reference/")
            self.assertEqual(nested["upload_tree"], "/reference/\n`-- index.html")

    def test_published_snapshot_provenance_and_unchanged_stage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline, stage = root / "published", root / "stage"
            baseline.mkdir()
            stage.mkdir()
            for directory in (baseline, stage):
                (directory / "index.html").write_bytes(b"same")
            result = compare_upload_tree.compare(stage, baseline, baseline_kind="published-snapshot", baseline_label="Verified publication record")
            self.assertEqual(result["baseline"]["kind"], "published-snapshot")
            self.assertEqual(result["uploads"], [])
            self.assertEqual(result["upload_tree"], "/")
            self.assertEqual(result["counts"]["unchanged_files"], 1)
            self.assertIn("did not verify the server", result["baseline_note"])

    def test_rejects_ambiguous_or_invalid_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / "nested"
            nested.mkdir()
            for stage, baseline, metadata in (
                (root, None, {"baseline_kind": "local-stage"}),
                (root, nested, {}),
                (root, root, {"baseline_kind": "local-stage", "baseline_label": "same"}),
                (nested, root, {"baseline_kind": "local-stage", "baseline_label": "overlapping"}),
                (root / "missing", None, {}),
                (root, None, {"remote_root": "/wiki/../other"}),
            ):
                with self.subTest(stage=stage, baseline=baseline, metadata=metadata):
                    with self.assertRaises(ValueError):
                        compare_upload_tree.compare(stage, baseline, **metadata)

    def test_cli_emits_parseable_exact_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            (stage / "a file.md").write_bytes(b"bytes")
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "compare_upload_tree.py"), "--stage", str(stage), "--json"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["stage_files"], [{"path": "a file.md", "bytes": 5, "sha256": hashlib.sha256(b"bytes").hexdigest()}])
            self.assertEqual(data["remote_root"], "/")
            self.assertEqual(data["upload_tree"], "/\n`-- a file.md")

    def test_symlinks_cannot_silently_include_outside_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root / "stage"
            stage.mkdir()
            outside = root / "private.txt"
            outside.write_bytes(b"private")
            try:
                (stage / "linked.txt").symlink_to(outside)
            except OSError:
                self.skipTest("symbolic links are unavailable for this account")
            with self.assertRaisesRegex(ValueError, "not links"):
                compare_upload_tree.compare(stage)


if __name__ == "__main__":
    unittest.main()
