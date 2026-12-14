"""Actual Gitleaks contract tests using disposable synthetic repositories."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MARKER = "GC_SYNTHETIC_FIXTURE_MARKER_12345"


@unittest.skipUnless(shutil.which("gitleaks"), "trusted Gitleaks binary not installed")
class RuntimeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="gc-gitleaks-test-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith("GIT_") and not k.startswith("GITLEAKS_CONFIG")}
        self.config = self.root / "fixture.toml"
        self.config.write_text(
            'title = "Synthetic fixtures only"\n[[rules]]\n'
            'id = "fixture-marker"\ndescription = "Synthetic marker"\n'
            "regex = '''GC_SYNTHETIC_FIXTURE_MARKER_[0-9]+'''\n"
        )
        self.env["GITLEAKS_CONFIG"] = str(self.config)
        self.clean = self.repo("clean checkout", "ordinary synthetic content")
        self.finding = self.repo("finding checkout", MARKER)

    def repo(self, name, content):
        directory = self.root / name
        directory.mkdir()
        def git(*args):
            subprocess.run(["git", "-C", str(directory), *args], env=self.env,
                           capture_output=True, check=True, timeout=20)
        git("init", "-q")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "fixture@example.invalid")
        git("config", "commit.gpgsign", "false")
        (directory / "example.txt").write_text(content + "\n")
        git("add", "example.txt")
        git("commit", "-qm", "synthetic fixture")
        return directory

    def run_scan(self, directory, env=None):
        return subprocess.run(
            [sys.executable, str(ROOT / "Gitleaks" / "scan_history.py"), str(directory)],
            env=self.env if env is None else env, capture_output=True, text=True,
            timeout=60, check=False,
        )

    def assert_finding(self, result):
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stderr.lower(), r"leaks? found")
        self.assertNotIn(MARKER, result.stdout + result.stderr)

    def test_clean_history(self):
        result = self.run_scan(self.clean)
        self.assertEqual(result.returncode, 0)
        self.assertIn("no leaks found", result.stderr.lower())

    def test_synthetic_finding_is_redacted(self):
        self.assert_finding(self.run_scan(self.finding))

    def test_checkout_scope_ignores_inherited_git_context(self):
        conflicting = dict(self.env, GIT_DIR=str(self.clean / ".git"))
        self.assert_finding(self.run_scan(self.finding, conflicting))
