"""Compatibility contracts using synthetic help output; no credentials."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from Gitleaks import scan_history


LEGACY = """Available Commands:
  detect      detect secrets in code
  protect     protect secrets in code
  version     display version

Flags:
  --help
"""
MODERN = """Available Commands:
  dir         scan directories
  git         scan Git repositories
  stdin       scan standard input

Flags:
  --help
"""


class CompatibilityTests(unittest.TestCase):
    def test_legacy(self):
        command = scan_history.scan_command("gitleaks", LEGACY, Path("/example/repo"))
        self.assertEqual(command[1], "detect")
        self.assertEqual(command[-2:], ["--source", "/example/repo"])
        self.assertIn("--redact", command)
        self.assertIn("--log-opts=--all", command)
        self.assertIn("--exit-code=1", command)

    def test_modern(self):
        command = scan_history.scan_command("gitleaks", MODERN, Path("/example/repo"))
        self.assertEqual(command[1], "git")
        self.assertEqual(command[-2:], ["--", "/example/repo"])
        self.assertIn("--redact", command)
        self.assertIn("--log-opts=--all", command)
        self.assertIn("--exit-code=1", command)

    def test_unknown_command_fails(self):
        with self.assertRaises(ValueError):
            scan_history.scan_command("gitleaks", "unsupported help output", Path("."))

    def test_prefer_modern_if_both_advertised(self):
        self.assertEqual(scan_history.scan_command("gitleaks",
            MODERN.replace("  dir", "  detect    legacy\n  dir"), Path("."))[1], "git")

    def test_missing_repo(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                scan_history.scan(directory)

    def test_missing_scanner(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / ".git").mkdir()
            with patch.object(scan_history.shutil, "which", return_value=None):
                with self.assertRaises(ValueError):
                    scan_history.scan(directory)

    def test_nonzero_scan_is_not_retried(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / ".git").mkdir()
            responses = [subprocess.CompletedProcess([], 0, LEGACY, ""),
                         subprocess.CompletedProcess([], 1)]
            with patch.object(scan_history.shutil, "which", return_value="/usr/bin/gitleaks"), \
                 patch.object(scan_history, "verify_checkout"), \
                 patch.object(scan_history.subprocess, "run", side_effect=responses) as run:
                self.assertEqual(scan_history.scan(directory), 1)
                self.assertEqual(run.call_count, 2)
                self.assertEqual(run.call_args.args[0][1], "detect")

    def test_help_failure_is_not_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / ".git").mkdir()
            with patch.object(scan_history.shutil, "which", return_value="/usr/bin/gitleaks"), \
                 patch.object(scan_history, "verify_checkout"), \
                 patch.object(scan_history.subprocess, "run", side_effect=subprocess.CalledProcessError(2, "help")) as run:
                with self.assertRaises(subprocess.CalledProcessError):
                    scan_history.scan(directory)
                self.assertEqual(run.call_count, 1)
