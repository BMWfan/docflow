#!/usr/bin/env python3
"""Synthetic release-guard tests; no GitHub connection or side effects."""
import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import Mock
import warnings
import zipfile

spec = importlib.util.spec_from_file_location("guards", Path(__file__).with_name("release-guards.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

class Guards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / "extension.zip"
        for path in g.BASE_FILES:
            f = self.root / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b"fixture")
        self.manifest("0.2.5")

    def manifest(self, value, **extra):
        (self.root / "manifest.json").write_text(json.dumps(
            {"manifest_version": 3, "version": value, **extra}), encoding="utf-8")

    def test_version_match_and_mismatch(self):
        self.assertEqual(g.check_release_version(self.root, "release/0.2.5"), "0.2.5")
        with self.assertRaises(ValueError):
            g.check_release_version(self.root, "release/0.3.0")

    def test_invalid_versions(self):
        for value in (None, 1, "0.3", "0.03.0", "0.3.0\n", "0.3.0;bad"):
            self.manifest(value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                g.read_manifest(self.root)

    def test_tag_exact_ref_and_absent(self):
        run = Mock(return_value=subprocess.CompletedProcess([], 2, b"", b""))
        g.require_new_tag("v0.3.0", run)
        self.assertEqual(run.call_args.args[0],
                         ["git", "ls-remote", "--exit-code", "--tags", "origin", "refs/tags/v0.3.0"])

    def test_existing_or_unreachable_tag(self):
        for code in (0, 1, 128):
            run = Mock(return_value=subprocess.CompletedProcess([], code, b"", b""))
            with self.subTest(code=code), self.assertRaises(ValueError):
                g.require_new_tag("v0.3.0", run)

    def test_tag_inconsistent_result(self):
        run = Mock(return_value=subprocess.CompletedProcess([], 2, b"unexpected", b""))
        with self.assertRaises(ValueError):
            g.require_new_tag("v0.3.0", run)

    def test_tag_timeout(self):
        run = Mock(side_effect=subprocess.TimeoutExpired("git", 30))
        with self.assertRaises(subprocess.TimeoutExpired):
            g.require_new_tag("v0.3.0", run)

    def test_stage_archive_and_offscreen(self):
        self.assertEqual(g.build_archive(self.root, self.archive), 29)
        with zipfile.ZipFile(self.archive) as z:
            self.assertIn("offscreen.html", z.namelist())
            self.assertNotIn(".github/adf-consumer.json", z.namelist())

    def test_product_archive(self):
        for path in g.DOCFLOW_FILES:
            (self.root / path).write_bytes(b"fixture")
        self.manifest("0.3.0", content_scripts=[{"js": sorted(g.DOCFLOW_FILES)}])
        self.assertEqual(g.build_archive(self.root, self.archive), 32)

    def test_missing_runtime(self):
        (self.root / "offscreen.html").unlink()
        with self.assertRaises(ValueError):
            g.build_archive(self.root, self.archive)

    def test_partial_product_runtime(self):
        (self.root / next(iter(g.DOCFLOW_FILES))).write_bytes(b"fixture")
        with self.assertRaises(ValueError):
            g.build_archive(self.root, self.archive)

    def test_unexpected_source_file(self):
        (self.root / "src/private.txt").write_bytes(b"fixture")
        with self.assertRaises(ValueError):
            g.build_archive(self.root, self.archive)

    def test_manifest_unknown_script(self):
        self.manifest("0.2.5", content_scripts=[{"js": ["private.js"]}])
        with self.assertRaises(ValueError):
            g.build_archive(self.root, self.archive)

    def test_source_symlink(self):
        (self.root / "src/content.js").unlink()
        (self.root / "src/content.js").symlink_to(self.root / "manifest.json")
        with self.assertRaises(ValueError):
            g.build_archive(self.root, self.archive)

    def test_extra_archive_member(self):
        g.build_archive(self.root, self.archive)
        with zipfile.ZipFile(self.archive, "a") as z:
            z.writestr("scripts/release-guards.py", b"fixture")
        with self.assertRaises(ValueError):
            g.verify_archive(self.root, self.archive)

    def test_duplicate_archive_member(self):
        g.build_archive(self.root, self.archive)
        with warnings.catch_warnings(), zipfile.ZipFile(self.archive, "a") as z:
            warnings.simplefilter("ignore", UserWarning)
            z.writestr("manifest.json", b"fixture")
        with self.assertRaises(ValueError):
            g.verify_archive(self.root, self.archive)

    def test_changed_source_after_build(self):
        g.build_archive(self.root, self.archive)
        (self.root / "src/content.js").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            g.verify_archive(self.root, self.archive)

    def test_archive_symlink(self):
        with zipfile.ZipFile(self.archive, "w") as z:
            for path in g.BASE_FILES:
                entry = zipfile.ZipInfo(path)
                entry.create_system = 3
                if path == "src/content.js":
                    entry.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(entry, (self.root / path).read_bytes())
        with self.assertRaises(ValueError):
            g.verify_archive(self.root, self.archive)

    def test_stale_zip_is_not_overwritten(self):
        self.archive.write_bytes(b"old")
        with self.assertRaises(FileExistsError):
            g.build_archive(self.root, self.archive)
        self.assertEqual(self.archive.read_bytes(), b"old")

if __name__ == "__main__":
    unittest.main()
