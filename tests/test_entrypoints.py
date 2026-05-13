import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cmd(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


class TestEntrypoints(unittest.TestCase):
    def test_inspector_cli_help_runs(self) -> None:
        result = run_cmd("-m", "inspector.cli", "--help")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("inspect", result.stdout)

    def test_main_help_runs(self) -> None:
        result = run_cmd("main.py", "--help")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("inspect", result.stdout)
