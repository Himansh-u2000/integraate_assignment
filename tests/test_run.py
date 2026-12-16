"""Whole-run tests: repeatable bytes, STOP behaviour, no network, untouched sources."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from northwind import pipeline
from northwind.settings import REPO_ROOT, load_settings

DATA_DIR = load_settings().data_dir


def run_cli(*args: str, hashseed: str = "0") -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = hashseed  # changes Python's internal ordering of sets
    return subprocess.run(
        [sys.executable, "-m", "northwind", "run", *args],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )


def read_folder(folder: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir()) if p.is_file()}


class RepeatableRunTest(unittest.TestCase):
    def test_two_runs_give_byte_identical_outputs(self):
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            first = run_cli("--output-dir", first_dir, hashseed="1")
            second = run_cli("--output-dir", second_dir, hashseed="2")
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)

            first_files = read_folder(Path(first_dir))
            second_files = read_folder(Path(second_dir))
            self.assertTrue(first_files, "the run wrote nothing")
            self.assertEqual(sorted(first_files), sorted(second_files))
            for name, data in first_files.items():
                self.assertEqual(data, second_files[name], f"{name} differs between two runs")
                self.assertNotIn(b"\r", data, f"{name} has a CRLF line ending")


class StopGateTest(unittest.TestCase):
    def test_missing_input_stops_and_leaves_no_statements(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp, "data")
            shutil.copytree(DATA_DIR, data)
            (data / "tb_uk.csv").unlink()
            out = Path(tmp, "out")
            out.mkdir()
            (out / "balance_sheet.json").write_text("{}", encoding="utf-8")  # left over from an "earlier run"
            (out / "my_notes.txt").write_text("not ours", encoding="utf-8")

            result = run_cli("--data-dir", str(data), "--output-dir", str(out))

            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            issues = json.loads((out / "issues.json").read_text(encoding="utf-8"))
            self.assertEqual(issues["run_status"], "STOPPED")
            self.assertEqual(issues["stopped_at"], "1 load")
            stop_issues = [i for i in issues["issues"] if i["severity"] == "STOP"]
            self.assertEqual([i["file"] for i in stop_issues], ["tb_uk.csv"])
            self.assertTrue(all(i["action"] == "blocked" for i in stop_issues))
            self.assertFalse((out / "balance_sheet.json").exists(), "a stale statement was not cleared")
            self.assertTrue((out / "my_notes.txt").exists(), "a file we do not own was deleted")
            manifest = json.loads((out / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertIsNone(manifest["inputs"]["data_files"]["tb_uk.csv"])
            self.assertEqual(manifest["gates"][-1]["result"], "STOP")


class SafetyTest(unittest.TestCase):
    def test_run_makes_no_network_calls(self):
        def refuse(*args, **kwargs):
            raise AssertionError("the engine tried to use the network")

        with tempfile.TemporaryDirectory() as out, mock.patch("socket.socket", side_effect=refuse), mock.patch(
            "socket.create_connection", side_effect=refuse
        ):
            result = pipeline.run(load_settings(output_dir=Path(out)))
        self.assertEqual(result.status, pipeline.COMPLETE)

    def test_source_files_are_never_modified(self):
        def snapshot():
            return {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in sorted(DATA_DIR.iterdir()) if p.is_file()}

        before = snapshot()
        with tempfile.TemporaryDirectory() as out:
            pipeline.run(load_settings(output_dir=Path(out)))
        self.assertEqual(before, snapshot())


if __name__ == "__main__":
    unittest.main()
