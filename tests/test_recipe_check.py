# Copyright (c) Microsoft Corporation.
# Licensed under the MIT license.
"""Tests for the recipe check: it grades a run's files against every chapter's Done when list.

Run: python -m unittest tests.test_recipe_check
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from zava_cold_chain import journey
from zava_cold_chain import recipe_check as rc

REFERENCE_SLUG = "cold-chain-production-readiness"


class TextRules(unittest.TestCase):
    def test_how_might_we_counts_distinct_questions_only(self):
        text = ("## How-might-we questions\n"
                "1. How might we warn night cover sooner?\n"
                "2. How might we keep scheduled defrosts quiet?\n"
                "2. How might we keep scheduled defrosts quiet?\n"
                "How might we statements follow\n"
                "* how might we page someone who can act?\n")
        self.assertEqual(rc.hmw_count(text), 3)

    def test_acceptance_case_ranges_expand(self):
        self.assertEqual(rc.ac_ids("covers AC-001\u2013AC-003 and AC-7"), {"AC-001", "AC-002", "AC-003", "AC-7"})
        self.assertEqual(rc.ac_ids("AC-010 to AC-011, AC-020"), {"AC-010", "AC-011", "AC-020"})

    def test_assumption_owners_come_from_an_owner_column_not_from_prose(self):
        no_column = ("| ID | Assumption | Source |\n|---|---|---|\n"
                     "| A-1 | Budget holds; this role has no clear owner yet | Panel |\n")
        self.assertEqual(rc.assumption_owners(no_column)[0], rc.FAIL)
        one_empty = ("| ID | Assumption | Owner |\n|---|---|---|\n"
                     "| A-1 | Budget holds | Finance |\n| A-2 | Phased rollout | |\n")
        verdict, detail = rc.assumption_owners(one_empty)
        self.assertEqual(verdict, rc.FAIL)
        self.assertIn("A-2", detail)
        filled = "* A-1: budget holds. Owner: Finance\n* A-2: phased rollout. Owner: Executive sponsor\n"
        self.assertEqual(rc.assumption_owners(filled)[0], rc.PASS)

    def test_negated_statuses_are_never_counted_as_resolved(self):
        cases = {"Status: resolved in plan v2": "resolved", "Accepted risk, owned by IT": "resolved",
                 "Status: unresolved": "open", "Status: not resolved": "open", "Not yet addressed": "open",
                 "Status: open": "open", "No decision yet": "open",
                 "Not fixed in v1; fixed in v2": "unclear"}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(rc.resolution(text), expected)


class EmptyRun(unittest.TestCase):
    """A folder where nobody has done anything: the negative control."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_every_done_when_line_is_quoted_by_a_rule(self):
        run = rc.Run(self.tmp, run_tests=False)
        lines = {c["id"]: c["done_when"] for c in run.doc["chapters"]}
        for chapter in rc.check(run)["chapters"]:
            sources = set()
            for rule in chapter["rules"]:
                if rule["source"] != "precondition":
                    sources.add(rule["source"])
                    self.assertEqual(rule["text"], lines[chapter["id"]][int(rule["source"][10:-1])])
            with self.subTest(chapter=chapter["id"]):
                self.assertEqual(sources, {f"done_when[{i}]" for i in range(len(lines[chapter["id"]]))})

    def test_nothing_done_is_missing_and_fails(self):
        report = rc.check(rc.Run(self.tmp, run_tests=False))
        status = {c["id"]: c["status"] for c in report["chapters"]}
        for cid in ("03", "04", "05", "06", "07", "08", "09", "11"):
            self.assertEqual(status[cid], rc.MISSING, cid)
        self.assertEqual(status["10"], rc.PEOPLE_ONLY)
        self.assertEqual(status["01"], rc.NOT_CHECKED)
        self.assertGreater(report["totals"][rc.FAIL], 0)

    def test_command_writes_reports_and_sets_the_exit_code(self):
        args = argparse.Namespace(root=str(self.tmp), slug=None, chapter="03", scorecard=None, seed=None,
                                  url=None, no_tests=True, out=self.tmp / "out")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rc.cli(args), 1)
        self.assertTrue((self.tmp / "out" / "report.json").is_file())
        self.assertIn("03 Design Thinking", (self.tmp / "out" / "report.md").read_text(encoding="utf-8"))
        args.root = str(self.tmp / "no-such-folder")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(rc.cli(args), 2)

    def test_manual_and_warn_never_make_a_chapter_evidenced(self):
        run = rc.Run(self.tmp, run_tests=False)
        chapter = next(c for c in run.doc["chapters"] if c["id"] == "07")
        ch = rc.Chapter(chapter, run)
        ch.add("an automatic rule", "auto", rc.PASS)
        ch.manual(2)
        self.assertEqual(ch.status(), rc.EVIDENCED)
        ch.add("a heuristic rule", "heuristic", rc.WARN)
        self.assertEqual(ch.status(), rc.PARTIAL)
        people = rc.Chapter(chapter, run)
        people.manual(2)
        self.assertEqual(people.status(), rc.PEOPLE_ONLY)

    def test_scorecard_for_another_seed_fails_and_a_failed_gate_is_named(self):
        card = {"scorecard": 1, "team": "Table 3", "seed": 2026, "qualified": False,
                "gates": [{"id": "routine", "label": "Routine nights raise no alarm", "applies": True, "passed": False}]}
        (self.tmp / "scorecards").mkdir()
        (self.tmp / "scorecards" / "table-3.json").write_text(json.dumps(card), encoding="utf-8")
        rules = rc.check(rc.Run(self.tmp, seed=7, run_tests=False), only="09")["chapters"][0]["rules"]
        by_source = {r["source"]: r for r in rules}
        self.assertEqual(by_source["done_when[2]"]["verdict"], rc.FAIL)
        self.assertEqual(by_source["done_when[3]"]["verdict"], rc.MANUAL)
        self.assertIn("Routine nights raise no alarm", by_source["done_when[3]"]["detail"])


class BaselineCost(unittest.TestCase):
    """Chapter 01's cost is a fact about the untouched code, so a table whose fix lowers it still passes."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for name in ("zava_cold_chain", "data", "nights"):
            shutil.copytree(journey.ROOT / name, self.tmp / name, ignore=shutil.ignore_patterns("__pycache__"))
        (self.tmp / "tests").mkdir()

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=self.tmp,
                       check=True, capture_output=True)

    def lower_the_cost(self):
        path = self.tmp / "data" / "business.json"
        spec = json.loads(path.read_text(encoding="utf-8"))
        next(a for a in spec["assumptions"] if a["key"] == "recall_cost_eur")["value"] = 1000
        path.write_text(json.dumps(spec), encoding="utf-8")

    def cost_rule(self):
        rules = rc.check(rc.Run(self.tmp, run_tests=False), only="01")["chapters"][0]["rules"]
        return next(r for r in rules if r["text"].startswith("Precondition: the silent-night replay"))

    def test_a_branch_that_lowers_the_cost_is_checked_against_main(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "baseline")
        self.git("switch", "-q", "-c", "table-3")
        self.lower_the_cost()
        rule = self.cost_rule()
        self.assertEqual(rule["verdict"], rc.PASS, rule["detail"])
        self.assertIn("main", rule["detail"])

    def test_changed_code_with_no_baseline_still_fails(self):
        self.lower_the_cost()
        self.assertEqual(self.cost_rule()["verdict"], rc.FAIL)


class ReferenceRun(unittest.TestCase):
    def test_reference_handoff_passes_the_countable_design_thinking_rules(self):
        run = rc.Run(journey.REFERENCE, slug=REFERENCE_SLUG, run_tests=False)
        rules = {r["source"]: r for r in rc.check(run, only="03")["chapters"][0]["rules"]}
        for source in ("done_when[0]", "done_when[2]", "done_when[4]"):
            with self.subTest(source=source):
                self.assertEqual(rules[source]["verdict"], rc.PASS, rules[source]["detail"])


if __name__ == "__main__":
    unittest.main()
