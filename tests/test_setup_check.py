# Copyright (c) Microsoft Corporation.
# Licensed under the MIT license.
"""Tests for the setup check. None of them run the real test suite, so the check never calls itself.

Run: python3 -m unittest tests.test_setup_check
"""
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

from zava_cold_chain import setup_check as sc


def _runner(code, output):
    return lambda *a, **k: subprocess.CompletedProcess(a, code, stdout="", stderr=output)


class Checks(unittest.TestCase):
    def test_old_python_fails_with_a_fix(self):
        r = sc.python_version((3, 8, 10))
        self.assertEqual(r.verdict, sc.FAIL)
        self.assertIn("3.9", r.fix)
        self.assertEqual(sc.python_version((3, 12, 1)).verdict, sc.PASS)

    def test_wrong_folder_says_where_to_go(self):
        with tempfile.TemporaryDirectory() as d:
            r = sc.working_folder(Path(d), root=sc.ROOT)
        self.assertEqual(r.verdict, sc.FAIL)
        self.assertIn(str(sc.ROOT), r.fix)
        self.assertEqual(sc.working_folder(sc.ROOT, root=sc.ROOT).verdict, sc.PASS)

    def test_hve_core_or_a_partial_copy_is_not_the_scenario(self):
        with tempfile.TemporaryDirectory() as d:
            r = sc.scenario_files(Path(d))
        self.assertEqual(r.verdict, sc.FAIL)
        self.assertIn("HVE Core", r.fix)
        self.assertIn(sc.CLONE_URL, r.fix)
        self.assertEqual(sc.scenario_files(sc.ROOT).verdict, sc.PASS)

    def test_git_missing_or_unzipped_copy(self):
        self.assertEqual(sc.git_repo(sc.ROOT, git=None).verdict, sc.FAIL)
        with tempfile.TemporaryDirectory() as d:
            r = sc.git_repo(Path(d), git="git")
        self.assertEqual(r.verdict, sc.WARN)
        self.assertIn(sc.CLONE_URL, r.fix)

    def test_main_or_detached_head_warns_to_make_a_branch(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
            subprocess.run(git + ["init", "-q", "-b", "main"], cwd=repo, check=True)
            subprocess.run(git + ["commit", "-q", "--allow-empty", "-m", "x"], cwd=repo, check=True)
            self.assertEqual(sc.git_repo(repo, git="git").verdict, sc.WARN)
            subprocess.run(git + ["checkout", "-q", "--detach"], cwd=repo, check=True)
            r = sc.git_repo(repo, git="git")
            self.assertEqual(r.verdict, sc.WARN)
            self.assertIn("detached", r.detail)
            self.assertIn("git switch -c", r.fix)
            subprocess.run(git + ["switch", "-q", "-c", "table-3"], cwd=repo, check=True)
            self.assertEqual(sc.git_repo(repo, git="git").verdict, sc.PASS)

    def test_busy_port_warns(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            s.listen()
            r = sc.port_free(s.getsockname()[1])
        self.assertEqual(r.verdict, sc.WARN)
        self.assertIn("--port", r.fix)

    def test_passing_tests_report_the_count(self):
        r = sc.tests(sc.ROOT, runner=_runner(0, "Ran 87 tests in 1.0s\n\nOK\n"))
        self.assertEqual((r.verdict, r.detail), (sc.PASS, "87 tests passed"))

    def test_failing_tests_name_the_test_and_the_next_step(self):
        for line in ("FAIL: test_x (tests.test_a.T)", "FAIL: test_x (tests.test_a.T.test_x)"):
            with self.subTest(line=line):
                r = sc.tests(sc.ROOT, runner=_runner(1, line + "\n----\nRan 87 tests in 1.0s\n\nFAILED (failures=1)\n"))
                self.assertEqual(r.verdict, sc.FAIL)
                self.assertIn("tests.test_a.T.test_x", r.detail)
                self.assertIn("-v", r.fix)

    def test_report_and_exit_code(self):
        rows = [sc.Result("a", sc.PASS, "ok"), sc.Result("b", sc.WARN, "hm", "do x")]
        self.assertEqual(sc.exit_code(rows), 0)
        rows.append(sc.Result("c", sc.FAIL, "no", "do y"))
        self.assertEqual(sc.exit_code(rows), 1)
        text = sc.report(rows)
        self.assertIn("Fix: do x", text)
        self.assertIn("Fix: do y", text)


if __name__ == "__main__":
    unittest.main()
