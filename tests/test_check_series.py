import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools import check_series


class SeriesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "registry-root"
        self.source = Path(temporary.name) / "source"
        self.source.mkdir()
        self.run_git("init", "-q")
        self.run_git("config", "user.name", "Fixture")
        self.run_git("config", "user.email", "fixture@example.invalid")
        self.run_git("config", "commit.gpgsign", "false")
        (self.source / "example.txt").write_text("one\n")
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "base")
        self.pin = self.run_git("rev-parse", "HEAD").decode().strip()
        patchdir = self.root / "Demo" / "patches"
        patchdir.mkdir(parents=True)
        (patchdir.parent / "README.md").write_text("Synthetic fixture")
        (self.root / "registry").mkdir()
        self.items = []
        for index, value in enumerate(("two", "three"), 1):
            (self.source / "example.txt").write_text(value + "\n")
            patch = self.run_git("diff", "--", "example.txt")
            path = patchdir / f"{index}.patch"
            path.write_bytes(patch)
            self.items.append({"path": path.relative_to(self.root).as_posix(),
                               "sha256": hashlib.sha256(patch).hexdigest()})
            self.run_git("add", ".")
            self.run_git("commit", "-qm", f"fixture {index}")
        self.expected = self.run_git("rev-parse", "HEAD^{tree}").decode().strip()
        self.project = dict(name="Demo", upstream="https://github.com/example/demo",
                            status="admitted", version="fixture", commit=self.pin,
                            license_review="synthetic fixture", patches=self.items)
        self.write_registry()

    def run_git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.source), *args])

    def write_registry(self):
        (self.root / "registry" / "projects.json").write_text(
            json.dumps({"schema": 1, "projects": [self.project]}))

    def test_ordered_series_and_source_preservation(self):
        (self.source / "example.txt").write_text("local dirty content\n")
        before = self.run_git("status", "--porcelain")
        head = self.run_git("rev-parse", "HEAD")
        result = check_series.check_series(self.root, "Demo", self.source)
        self.assertEqual(result["base_commit"], self.pin)
        self.assertEqual(result["result_tree"], self.expected)
        self.assertEqual(result["patch_count"], 2)
        self.assertEqual(self.run_git("status", "--porcelain"), before)
        self.assertEqual(self.run_git("rev-parse", "HEAD"), head)
        self.assertEqual((self.source / "example.txt").read_text(), "local dirty content\n")

    def test_wrong_order(self):
        self.project["patches"] = list(reversed(self.items))
        self.write_registry()
        with self.assertRaises(ValueError):
            check_series.check_series(self.root, "Demo", self.source)

    def test_wrong_base(self):
        self.project["commit"] = self.run_git("rev-parse", "HEAD").decode().strip()
        self.write_registry()
        with self.assertRaises(ValueError):
            check_series.check_series(self.root, "Demo", self.source)

    def test_missing_pin(self):
        self.project["commit"] = "a" * 40
        self.write_registry()
        with self.assertRaises(ValueError):
            check_series.check_series(self.root, "Demo", self.source)

    def test_digest_mismatch(self):
        (self.root / self.items[0]["path"]).write_text("changed")
        with self.assertRaises(ValueError):
            check_series.check_series(self.root, "Demo", self.source)

    def test_unknown_project(self):
        with self.assertRaises(ValueError):
            check_series.check_series(self.root, "Unknown", self.source)

    def test_candidate(self):
        for item in self.items:
            (self.root / item["path"]).unlink()
        self.project.update(status="candidate", version=None, commit=None,
                            license_review=None, patches=[])
        self.write_registry()
        with self.assertRaises(ValueError):
            check_series.check_series(self.root, "Demo", self.source)
