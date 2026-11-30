# Recipe Validation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Grade any workshop run against all 11 chapters' Done when lists, and explain the result in a clear offline deck.

**Architecture:** One standard-library module, `zava_cold_chain/recipe_check.py`, reads artifact paths and Done when text from `workshop/` through `zava_cold_chain.journey`, applies one rule function per chapter to a run's root, and writes `report.json` and `report.md`. A `recipe-check` subcommand exposes it. A static deck in `docs/recipe-validation/` quotes two real runs: the negative control (`main` as shipped) and the recorded reference run.

**Tech Stack:** Python 3.9 standard library (`unittest`, `re`, `subprocess`, `pathlib`), plain HTML, CSS and JavaScript for the deck.

Spec: [2026-11-30-recipe-validation-design.md](../specs/2026-11-30-recipe-validation-design.md). One change found while planning: a fifth chapter status, **NOT CHECKED**, for chapters whose automatic rules were all skipped (for example chapter 01 in a folder with no code). Calling those PARTIAL would mislead.

---

## Files

| File | Responsibility |
|---|---|
| Create `zava_cold_chain/recipe_check.py` | Markdown helpers, the `Run` context (files, tests, replay, git), the `Chapter` rule collector, one function per chapter, report writers and `cli()` |
| Modify `zava_cold_chain/__main__.py` | The `recipe-check` subcommand |
| Create `tests/test_recipe_check.py` | Focused tests: text rules, negative control, exit codes, statuses, scorecard, reference run |
| Modify `.gitignore` | Ignore `recipe-check/` output |
| Create `docs/recipe-validation/evidence/negative-control.md`, `reference-run.md` and their `.json` | The two evidence runs the deck quotes |
| Create `docs/recipe-validation/index.html` | The 11-slide deck |
| Modify `README.md` | A "Validate a run" section |

### Task 1: Tests first

**Files:**
- Create: `tests/test_recipe_check.py`

- [ ] **Step 1: Write the failing tests**

```python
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


class ReferenceRun(unittest.TestCase):
    def test_reference_handoff_passes_the_countable_design_thinking_rules(self):
        run = rc.Run(journey.REFERENCE, slug=REFERENCE_SLUG, run_tests=False)
        rules = {r["source"]: r for r in rc.check(run, only="03")["chapters"][0]["rules"]}
        for source in ("done_when[0]", "done_when[2]", "done_when[4]"):
            with self.subTest(source=source):
                self.assertEqual(rules[source]["verdict"], rc.PASS, rules[source]["detail"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run them to check they fail**

Run: `python3 -m unittest tests.test_recipe_check`
Expected: `ImportError: cannot import name 'recipe_check'`.

### Task 2: The checker

**Files:**
- Create: `zava_cold_chain/recipe_check.py`

- [ ] **Step 1: Write the module**

```python
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT license.
"""Recipe check: grade one workshop run against every chapter's Done when list.

The recipe is the 11-chapter workshop in workshop/. A run is the folder where a table, or the recorded
reference run, followed it with HVE Core agents. Artifact paths and Done when text are read from workshop/
each time, so the report always quotes the current chapter text. MANUAL and WARN never count as PASS.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from . import journey

PASS, FAIL, WARN, MANUAL, SKIP = "PASS", "FAIL", "WARN", "MANUAL", "SKIP"
VERDICTS = (PASS, FAIL, WARN, MANUAL, SKIP)
EVIDENCED, PARTIAL, MISSING, PEOPLE_ONLY, NOT_CHECKED = "EVIDENCED", "PARTIAL", "MISSING", "PEOPLE ONLY", "NOT CHECKED"
STATUSES = (EVIDENCED, PARTIAL, MISSING, PEOPLE_ONLY, NOT_CHECKED)
TEST_TIMEOUT = 900

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
AC_RANGE = re.compile(r"\bAC-(\d{1,4})(?:\s*(?:\u2013|\u2014|-|to|through)\s*(?:AC-)?(\d{1,4})\b)?")
FX = re.compile(r"\bFX-(\d+)\b")
FIX_WORDS = re.compile(r"\bFX-\d+\b|\bwe (?:will|should|must) (?:build|add|implement|change)\b|\bthe (?:fix|solution) is\b", re.I)
TAG = re.compile(r"(?:[(\[]|\*\*|\bstatus:?\s*)(validated|assumed|unknown|conflicting)\b"
                 r"|\b(validated|assumed|unknown|conflicting)(?:[)\]:]|\*\*)", re.I)
DATE = re.compile(r"\b20\d\d\b|\bQ[1-4]\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d"
                  r"|\bwithin\s+\d+\s+(?:day|week|month|year)s?\b|\bmonths?\s+\d+\b|\b\d+\s+months?\b", re.I)
OWNER = re.compile(r"\bowner|\bowned by\b|\baccountable\b", re.I)
RESOLVED = re.compile(r"resolv\w*|\baccepted\b|\baddressed\b|\bfixed\b|\bcorrect(?:ed|ion)\b", re.I)
OUTCOME = re.compile(r"\bpass(?:ed|es)?\b|\bfollow[- ]up\b|\bresidual work\b|\bconformant\b", re.I)
SCENARIO = ("import json\n"
            "from zava_cold_chain import business, simulator\n"
            "w = simulator.run_night('silent-night')\n"
            "n = simulator.run_night('normal')\n"
            "print(json.dumps({'cost': round(business.night_cost(w)['total_eur']), 'normal_alarms': len(n.store.alarms())}))")


# ---------- Reading Markdown ----------

def sections(text: str) -> list:
    """(level, heading, body) for every Markdown heading; a body runs to the next heading of the same or a higher level."""
    lines = text.splitlines()
    heads = [(i, len(m.group(1)), m.group(2)) for i, line in enumerate(lines) for m in [HEADING.match(line)] if m]
    out = []
    for n, (i, level, head) in enumerate(heads):
        end = next((j for j, lvl, _ in heads[n + 1:] if lvl <= level), len(lines))
        out.append((level, head, "\n".join(lines[i + 1:end])))
    return out


def section_text(text: str, pattern: str, nested: bool = True) -> Optional[str]:
    """The bodies of every heading that matches pattern, joined. nested=False stops each body at its first subheading."""
    bodies = [body for _, head, body in sections(text) if re.search(pattern, head, re.I)]
    if not bodies:
        return None
    if not nested:
        bodies = [re.split(r"(?m)^#{1,6}\s", body, maxsplit=1)[0] for body in bodies]
    return "\n".join(bodies)


def ac_ids(text: str) -> set:
    """Acceptance case IDs such as AC-001, with ranges like AC-001 to AC-003 expanded."""
    ids = set()
    for m in AC_RANGE.finditer(text):
        first, last = m.group(1), m.group(2)
        lo = int(first)
        hi = int(last) if last else lo
        if hi < lo or hi - lo > 200:
            hi = lo
        ids.update(f"AC-{n:0{len(first)}d}" for n in range(lo, hi + 1))
    return ids


def hmw_count(text: str) -> int:
    """Distinct lines that ask a how-might-we question."""
    return len({line.strip() for line in text.splitlines() if re.search(r"\bhow might we\b.*\?", line, re.I)})


def claim_labels(text: str) -> Dict[str, int]:
    """How often each claim label is used as a tag, for example (assumed), [validated] or **unknown**."""
    counts: Dict[str, int] = {}
    for m in TAG.finditer(text):
        label = (m.group(1) or m.group(2)).lower()
        counts[label] = counts.get(label, 0) + 1
    return counts


def must_not_change(text: str) -> Optional[str]:
    """The first line saying a scheduled defrost that ends on time raises no alarm."""
    for line in text.splitlines():
        if (re.search(r"defrost", line, re.I) and re.search(r"scheduled|planned|on[- ]time", line, re.I)
                and re.search(r"\bno (?:\w+ )?alarm|\bnot (?:raise|page|trigger)|\bnever (?:raise|page)|\bwithout (?:an? )?alarm", line, re.I)):
            return line.strip()
    return None


def _failure_case(p: str) -> bool:
    raises = re.search(r"\b(?:raises?|fires?|pages?|escalates?)\b[^.]*\balarm|\balarm\b[^.]*\b(?:is raised|fires|is sent)", p, re.I)
    warm = re.search(r"indefinite|silent|warm|above (?:its|the) (?:safe )?limit|does not end|never ends|not recovered", p, re.I)
    return bool(raises and warm) and must_not_change(p) is None


def _planned_case(p: str) -> bool:
    return bool(re.search(r"vendor|maintenance|planned|fleet command|approved (?:change|command|window|work)", p, re.I))


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().replace("-", " "))


def _short(text: str, n: int = 140) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "\u2026"


def characters() -> List[str]:
    """The five people coaches play in chapter 03, from docs/facilitator.md."""
    body = section_text((journey.ROOT / "docs" / "facilitator.md").read_text(encoding="utf-8"), r"^character cards$") or ""
    return [m.group(1).strip() for m in re.finditer(r"(?m)^###\s+(.+)$", body)]


def known_fixes() -> set:
    return {f["id"] for f in json.loads((journey.ROOT / "data" / "fixes.json").read_text(encoding="utf-8"))["fixes"]}


# ---------- One run ----------

@dataclass
class Rule:
    id: str
    source: str
    text: str
    kind: str
    verdict: str
    detail: str = ""
    evidence: List[str] = field(default_factory=list)


class Run:
    """One workspace to check, and the answers that are slow to get (tests, replay, git), each worked out once."""

    def __init__(self, root: Path, slug: Optional[str] = None, scorecard: Optional[Path] = None,
                 seed: Optional[int] = None, url: Optional[str] = None, run_tests: bool = True) -> None:
        self.doc = journey.content()
        self.root = Path(root).resolve()
        self.slug = slug or self.doc["project_slug"]
        self.scorecard, self.seed, self.url, self.run_tests = scorecard, seed, url, run_tests
        self.artifacts = {a["id"]: a for a in self.doc["artifacts"]}
        self.has_code = (self.root / "zava_cold_chain").is_dir() and (self.root / "tests").is_dir()
        self._cache: dict = {}

    def pattern(self, artifact_id: str) -> str:
        return self.artifacts[artifact_id]["path"].replace(self.doc["project_slug"], self.slug)

    def files(self, pattern: str) -> List[Path]:
        """Files under the root for a relative path or glob, newest first."""
        if ".." in Path(pattern).parts:
            return []
        found = self.root.glob(pattern) if any(c in pattern for c in "*?[") else [self.root / pattern]
        return sorted((p for p in found if p.is_file()), key=lambda p: p.stat().st_mtime, reverse=True)

    def artifact(self, artifact_id: str) -> List[Path]:
        return self.files(self.pattern(artifact_id))

    def rel(self, path: Path) -> str:
        try:
            return Path(path).resolve().relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    @staticmethod
    def read(path: Path) -> str:
        return Path(path).read_text(encoding="utf-8", errors="replace")

    def _once(self, key: str, work: Callable):
        if key not in self._cache:
            self._cache[key] = work()
        return self._cache[key]

    def unittest(self) -> Tuple[str, str]:
        """python -m unittest in the root, run once per check."""
        if not self.has_code:
            return SKIP, "No zava_cold_chain package and tests folder under this root, so there is no code to test."
        if not self.run_tests:
            return SKIP, "Skipped with --no-tests."

        def work():
            try:
                p = subprocess.run([sys.executable, "-m", "unittest"], cwd=self.root, capture_output=True,
                                   text=True, timeout=TEST_TIMEOUT)
            except subprocess.TimeoutExpired:
                return FAIL, f"python -m unittest did not finish in {TEST_TIMEOUT} seconds."
            tail = [line for line in p.stderr.splitlines() if line.startswith(("Ran ", "OK", "FAILED"))]
            return (PASS if p.returncode == 0 else FAIL), " ".join(tail) or f"Exit code {p.returncode}."
        return self._once("unittest", work)

    def scenario(self) -> Optional[dict]:
        """The silent-night cost and the normal night's alarm count, from the root's own code."""
        if not self.has_code:
            return None

        def work():
            try:
                p = subprocess.run([sys.executable, "-c", SCENARIO], cwd=self.root, capture_output=True, text=True, timeout=300)
            except subprocess.TimeoutExpired:
                return {"error": "the replay did not finish in 300 seconds"}
            if p.returncode:
                return {"error": (p.stderr.strip().splitlines() or [f"exit code {p.returncode}"])[-1]}
            return json.loads(p.stdout.strip().splitlines()[-1])
        return self._once("scenario", work)

    def git(self, *args: str) -> Optional[str]:
        try:
            p = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return p.stdout.strip() if p.returncode == 0 else None

    def is_git_root(self) -> bool:
        top = self._once("git_root", lambda: self.git("rev-parse", "--show-toplevel"))
        return top is not None and Path(top).resolve() == self.root

    def scorecards(self) -> List[Path]:
        if self.scorecard:
            path = Path(self.scorecard)
            return [path] if path.is_file() else []
        return self.files("scorecards/*.json")


class Chapter:
    """Collects one chapter's rules. Each rule quotes its Done when line, or says it checks a precondition."""

    def __init__(self, chapter: dict, run: Run) -> None:
        self.c, self.run, self.rules, self.missing = chapter, run, [], False

    def add(self, source, kind: str, verdict: str, detail: str = "", evidence=()) -> None:
        line = isinstance(source, int)
        self.rules.append(Rule(f"{self.c['id']}.{len(self.rules) + 1}", f"done_when[{source}]" if line else "precondition",
                               self.c["done_when"][source] if line else source, kind, verdict, detail,
                               [self.run.rel(p) for p in evidence]))

    def manual(self, source: int, detail: str = "Only a person can confirm this.") -> None:
        self.add(source, "manual", MANUAL, detail)

    def main(self, source: int, artifact_id: str, content: Optional[Callable[[str], Tuple[bool, str]]] = None) -> List[Path]:
        """The chapter's main artifact. When it's missing, the chapter is MISSING."""
        files = self.run.artifact(artifact_id)
        self.missing = not files
        if not files:
            self.add(source, "auto", FAIL, f"Nothing at {self.run.pattern(artifact_id)}.")
        elif content:
            ok, detail = content(self.run.read(files[0]))
            self.add(source, "auto", PASS if ok else FAIL, detail, files[:1])
        else:
            self.add(source, "auto", PASS, f"Found {len(files)} file(s).", files[:3])
        return files

    def need(self, source: int, kind: str, files: List[Path], what: str) -> bool:
        """Fail the rule when there is nothing to read. Returns whether there is."""
        if not files:
            self.add(source, kind, FAIL, f"Nothing to check: no {what}.")
        return bool(files)

    def status(self) -> str:
        if self.missing:
            return MISSING
        auto = [r for r in self.rules if r.kind != "manual"]
        if not auto:
            return PEOPLE_ONLY
        if all(r.verdict == SKIP for r in auto):
            return NOT_CHECKED
        if all(r.verdict in (PASS, SKIP) for r in auto):
            return EVIDENCED
        return PARTIAL


def _tests(ch: Chapter, source: int) -> None:
    verdict, detail = ch.run.unittest()
    ch.add(source, "auto", verdict, detail)


def _branch(ch: Chapter, source: int) -> None:
    if not ch.run.is_git_root():
        ch.add(source, "auto", SKIP, "The root isn't the top of a git repository.")
        return
    name = ch.run.git("branch", "--show-current") or ""
    if name in ("", "main", "master"):
        ch.add(source, "auto", FAIL, f"On {name or 'a detached HEAD'}; each table works on its own branch.")
    else:
        ch.add(source, "auto", PASS, f"On branch {name}.")


# ---------- The 11 chapters ----------

def ch01(ch: Chapter) -> None:
    expected = int(re.search(r"\u20ac([\d,]+)", ch.c["done_when"][0]).group(1).replace(",", ""))
    cost_rule = f"Precondition: the silent-night replay costs the pilot region \u20ac{expected:,}"
    quiet_rule = "Precondition: on the normal night, scheduled defrosts that end on time raise no alarm"
    facts = ch.run.scenario()
    if facts is None:
        ch.add(cost_rule, "auto", SKIP, "No code under this root.")
        ch.add(quiet_rule, "auto", SKIP, "No code under this root.")
    elif "error" in facts:
        ch.add(cost_rule, "auto", FAIL, f"The replay failed: {facts['error']}.")
        ch.add(quiet_rule, "auto", FAIL, f"The replay failed: {facts['error']}.")
    else:
        ch.add(cost_rule, "auto", PASS if facts["cost"] == expected else FAIL, f"The replay gives \u20ac{facts['cost']:,}.")
        ch.add(quiet_rule, "auto", PASS if facts["normal_alarms"] == 0 else FAIL,
               f"{facts['normal_alarms']} alarm(s) on the normal night.")
    for i in range(len(ch.c["done_when"])):
        ch.manual(i, "The table writes this down; a coach checks it.")


def ch02(ch: Chapter) -> None:
    _tests(ch, 0)
    url = ch.run.url
    if url:
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                code = response.status
            ch.add(1, "auto", PASS if code == 200 else FAIL, f"{url} answered {code}.")
        except (OSError, ValueError) as e:
            ch.add(1, "auto", FAIL, f"{url} did not answer: {e}.")
    else:
        ch.manual(1, "Run with --url http://127.0.0.1:8740 to check it here, or a person opens it.")
    ch.manual(2, "A person looks at the agent picker in Copilot Chat.")
    ch.manual(3, "A person looks at Session Target in Copilot Chat.")
    _branch(ch, 4)


def ch03(ch: Chapter) -> None:
    run = ch.run
    files = ch.main(0, "dt-handoff")
    text = run.read(files[0]) if files else ""
    if ch.need(1, "heuristic", files, "problem-space handoff"):
        body = section_text(text, r"problem (?:statement|definition)")
        if body is None:
            ch.add(1, "heuristic", FAIL, "No problem statement heading.", files[:1])
        else:
            fix = FIX_WORDS.search(body)
            ch.add(1, "heuristic", WARN if fix else PASS,
                   f'The problem statement names a fix: "{fix.group(0)}".' if fix else "Problem statement found; it names no fix.",
                   files[:1])
    if ch.need(2, "auto", files, "problem-space handoff"):
        n = hmw_count(text)
        ch.add(2, "auto", PASS if n >= 3 else FAIL, f"{n} how-might-we question(s).", files[:1])
    if ch.need(3, "heuristic", files, "problem-space handoff"):
        used = claim_labels(text)
        verdict = PASS if len(used) >= 2 else WARN if used else FAIL
        detail = ("Labels used as tags: " + ", ".join(f"{k} \u00d7{v}" for k, v in sorted(used.items()))) if used \
            else "No claim is tagged validated, assumed, unknown or conflicting."
        ch.add(3, "heuristic", verdict, detail, files[:1])
    if ch.need(4, "auto", files, "problem-space handoff"):
        folder = files[0].parent
        notes = _normalise(" ".join(run.read(p) for p in sorted(folder.rglob("*.md"))))
        missing = [name for name in characters() if _normalise(name) not in notes]
        ch.add(4, "auto", FAIL if missing else PASS,
               ("Not found: " + ", ".join(missing)) if missing else "All five characters appear in the notes.", [folder])


def ch04(ch: Chapter) -> None:
    files = ch.main(0, "brd")
    text = ch.run.read(files[0]) if files else ""
    if ch.need(1, "heuristic", files, "BRD"):
        goals = section_text(text, r"goal|objective")
        line = next((l for l in (goals or "").splitlines() if re.search(r"\d", l) and DATE.search(l)), None)
        if goals is None:
            ch.add(1, "heuristic", FAIL, "No goals or objectives heading.", files[:1])
        else:
            ch.add(1, "heuristic", PASS if line else WARN,
                   f'"{_short(line)}"' if line else "No goal line has both a number and a date.", files[:1])
    if ch.need(2, "heuristic", files, "BRD"):
        body = section_text(text, r"assumption", nested=False)
        if body is None:
            ch.add(2, "heuristic", FAIL, "No assumptions heading.", files[:1])
        else:
            ch.add(2, "heuristic", PASS if OWNER.search(body) else WARN,
                   "The assumptions section names owners." if OWNER.search(body)
                   else "The assumptions section doesn't name an owner for each assumption.", files[:1])
    if ch.need(3, "heuristic", files, "BRD"):
        line = must_not_change(text)
        ch.add(3, "heuristic", PASS if line else FAIL,
               f'"{_short(line)}"' if line else "No line says a scheduled defrost that ends on time raises no alarm.", files[:1])


def ch05(ch: Chapter) -> None:
    run = ch.run
    files = ch.main(0, "prd")
    if ch.need(1, "heuristic", files, "PRD"):
        body = section_text(run.read(files[0]), r"acceptance")
        if body is None:
            ch.add(1, "heuristic", FAIL, "No acceptance criteria heading.", files[:1])
        else:
            paras = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
            kinds = {"the failure": _failure_case, "what must not change": lambda p: must_not_change(p) is not None,
                     "planned work": _planned_case}
            found = {}
            for name, test in kinds.items():
                hit = next((p for p in paras if test(p)), None)
                if hit is not None:
                    found[name] = (sorted(ac_ids(hit)) or ["a case"])[0]
            missing = [name for name in kinds if name not in found]
            detail = "; ".join(f"{name}: {case}" for name, case in found.items())
            ch.add(1, "heuristic", WARN if missing else PASS,
                   (detail + "; " if detail else "") + ("no case for " + ", ".join(missing) if missing else "all three found"), files[:1])
    plans = run.artifact("security-plan") + run.artifact("rai-plan")
    ch.add(2, "auto", PASS if plans else FAIL,
           f"Found {', '.join(run.rel(p) for p in plans)}." if plans else "Neither a security plan nor an RAI plan.", plans)
    if ch.need(3, "auto", plans, "security or RAI plan"):
        beside = [p for plan in plans for p in sorted(plan.parent.glob("*handoff*.md"))]
        ch.add(3, "auto", PASS if beside else FAIL,
               f"Found {len(beside)} backlog handoff file(s)." if beside else "No *handoff*.md beside either plan.", beside)


def ch06(ch: Chapter) -> None:
    run = ch.run
    files = ch.main(0, "work-items")
    text = "\n".join(run.read(p) for p in files)
    prd = run.artifact("prd")
    if ch.need(1, "auto", files, "work-item handoff") and ch.need(1, "auto", prd, "PRD to compare with"):
        prd_text = run.read(prd[0])
        wanted = ac_ids(section_text(prd_text, r"acceptance") or prd_text)
        missing = sorted(wanted - ac_ids(text))
        if not wanted:
            ch.add(1, "auto", WARN, "The PRD has no AC-nnn IDs to trace.", prd[:1])
        else:
            ch.add(1, "auto", FAIL if missing else PASS,
                   f"{len(wanted) - len(missing)} of {len(wanted)} acceptance cases appear on a work item"
                   + (": missing " + ", ".join(missing[:8]) + ("\u2026" if len(missing) > 8 else "") if missing else "."), files[:3])
    if ch.need(2, "heuristic", files, "work-item handoff"):
        allowed = known_fixes()
        items = [(head, body) for level, head, body in sections(text) if level >= 2
                 and re.search(r"\b(?:WI|issue|story|task|feature|bug|work item|item)\b|#\d+|\bWI-\d+", head, re.I)]
        bad = [head for head, body in items if not ({f"FX-{n}" for n in FX.findall(head + body)} & allowed)
               or {f"FX-{n}" for n in FX.findall(head + body)} - allowed]
        if not items:
            ch.add(2, "heuristic", WARN, "No work-item headings found; a person checks each item names a fix.", files[:3])
        else:
            ch.add(2, "heuristic", FAIL if bad else PASS,
                   ("Without one of FX-1 to FX-8: " + "; ".join(_short(b, 60) for b in bad[:5])) if bad
                   else f"All {len(items)} work item(s) name a fix.", files[:3])
    ch.manual(3, "A person checks the repository's Issues tab: the plan is a handoff file, not created issues.")


def ch07(ch: Chapter) -> None:
    files = ch.main(0, "sprint-plan")
    if ch.need(1, "heuristic", files, "sprint plan"):
        text = ch.run.read(files[0])
        fixes, cases = sorted({f"FX-{n}" for n in FX.findall(text)}), ac_ids(text)
        if not fixes:
            ch.add(1, "heuristic", FAIL, "Names no fix from FX-1 to FX-8.", files[:1])
        elif len(fixes) > 1:
            ch.add(1, "heuristic", WARN, f"Names {', '.join(fixes)}; a table commits to one fix.", files[:1])
        elif not cases:
            ch.add(1, "heuristic", WARN, f"Names {fixes[0]} but no AC-nnn acceptance cases.", files[:1])
        else:
            ch.add(1, "heuristic", PASS, f"{fixes[0]} with {len(cases)} acceptance case(s).", files[:1])
    ch.manual(2, "The facilitator checks the table-to-fix list.")
    _branch(ch, 3)


def ch08(ch: Chapter) -> None:
    run = ch.run

    def says_data(text: str) -> Tuple[bool, str]:
        ok = bool(re.search(r"\bdata\b", text, re.I) and re.search(r"\b(?:never|not)\s+(?:as\s+|be\s+)?instructions\b", text, re.I))
        return ok, "Says notes are data, never instructions." if ok else "Doesn't say notes are data, never instructions."

    ch.main(0, "repo-rules", says_data)
    research = run.artifact("rpi-research")
    if ch.need(1, "heuristic", research, "research file"):
        head = "\n".join(run.read(research[0]).splitlines()[:80])
        m = re.search(r"(?im)^.*\bstatus\b.*\b(?:ready|complete|completed)\b.*$", head)
        ch.add(1, "heuristic", PASS if m else WARN,
               f'"{_short(m.group(0))}"' if m else "No status line saying ready or complete in the first 80 lines.", research[:1])
    plans = run.artifact("rpi-plan")
    if ch.need(2, "heuristic", plans, "plan"):
        folder = run.root / ".copilot-tracking" / "reviews" / "plans"
        critiques = sorted(folder.rglob("*critique*.md")) if folder.is_dir() else []
        highs, still_open = [], []
        for path in critiques:
            for _, head, body in sections(run.read(path)):
                if re.search(r"\[(?:high|critical)\]", head, re.I):
                    highs.append(head)
                    if not RESOLVED.search(body):
                        still_open.append(head.split(":")[0])
        if not critiques:
            ch.add(2, "heuristic", WARN, "A plan exists, but no critique under .copilot-tracking/reviews/plans/.", plans[:1])
        else:
            ch.add(2, "heuristic", FAIL if still_open else PASS,
                   ("Not resolved: " + ", ".join(still_open)) if still_open
                   else f"{len(highs)} High or Critical finding(s), each resolved or accepted.", plans[:1] + critiques[:1])
    changes = run.artifact("rpi-changes")
    ch.add(3, "auto", PASS if changes else FAIL,
           f"Found {len(changes)} changes record(s)." if changes else f"Nothing at {run.pattern('rpi-changes')}.", changes[:1])
    _tests(ch, 4)


def ch09(ch: Chapter) -> None:
    run = ch.run
    reviews = ch.main(0, "rpi-review")
    if ch.need(1, "heuristic", reviews, "review record"):
        scope_from = run.artifact("sprint-plan")[:1] or run.artifact("rpi-plan")[:1]
        scope = ac_ids(run.read(scope_from[0])) if scope_from else set()
        text = run.read(reviews[0])
        missing, outcome = sorted(scope - ac_ids(text)), OUTCOME.search(text)
        if not scope:
            ch.add(1, "heuristic", WARN, "No sprint plan or plan names AC-nnn cases, so the cases in scope are unknown.", reviews[:1])
        elif missing:
            ch.add(1, "heuristic", FAIL, f"Not in the review: {', '.join(missing)} (scope from {run.rel(scope_from[0])}).", reviews[:1])
        elif not outcome:
            ch.add(1, "heuristic", WARN, "Mentions every case in scope but records no outcome.", reviews[:1])
        else:
            ch.add(1, "heuristic", PASS, f"All {len(scope)} case(s) in scope ({', '.join(sorted(scope))}, from "
                   f"{run.rel(scope_from[0])}) appear, with outcome \"{outcome.group(0)}\".", reviews[:1])
    cards = run.scorecards()
    card = None
    if ch.need(2, "auto", cards, "Night Gauntlet scorecard"):
        try:
            data = json.loads(run.read(cards[0]))
        except ValueError:
            data = None
        if not isinstance(data, dict) or "qualified" not in data:
            ch.add(2, "auto", FAIL, "Not a Night Gauntlet scorecard.", cards[:1])
        else:
            card = data
            if run.seed is not None and data.get("seed") != run.seed:
                ch.add(2, "auto", FAIL, f"Seed {data.get('seed')}, but the announced seed is {run.seed}.", cards[:1])
            else:
                ch.add(2, "auto", PASS, f"Team {data.get('team')}, seed {data.get('seed')}"
                       + ("." if run.seed is not None else " (no --seed given to compare)."), cards[:1])
    if card is None:
        ch.add(3, "auto", FAIL, "Nothing to check: no valid scorecard.")
    elif card.get("qualified") is True:
        ch.add(3, "auto", PASS, "QUALIFIED for the Investment Board.", cards[:1])
    else:
        failed = [g.get("label", g.get("id")) for g in card.get("gates", []) if g.get("applies") and not g.get("passed")]
        ch.add(3, "manual", MANUAL, "Not qualified. Failed gate(s): " + (", ".join(failed) or "none recorded")
               + ". The table names them.", cards[:1])


def ch10(ch: Chapter) -> None:
    ch.manual(0, "A person checks the pull request on GitHub.")
    ch.manual(1, "A person reads the pull request description.")
    ch.manual(2, "The facilitator times the presentation.")
    ch.manual(3, "A person checks the Investment Board screen.")


def ch11(ch: Chapter) -> None:
    run = ch.run
    files = ch.main(0, "incident-record")
    text = run.read(files[0]) if files else ""
    if ch.need(1, "auto", files, "incident record"):
        heads = " | ".join(head.lower() for _, head, _ in sections(text))
        wanted = {"triage": r"triage", "diagnosis": r"diagnos", "mitigation": r"mitigat", "root cause": r"root[- ]cause"}
        missing = [name for name, p in wanted.items() if not re.search(p, heads)]
        ch.add(1, "auto", FAIL if missing else PASS,
               ("No section for " + ", ".join(missing)) if missing else "Has all four sections.", files[:1])
    if ch.need(2, "heuristic", files, "incident record"):
        if re.search(r"\bhot ?fix\b", text, re.I):
            ch.add(2, "heuristic", PASS, "Records a hotfix decision.", files[:1])
        elif re.search(r"follow[- ]up", text, re.I) and OWNER.search(text):
            ch.add(2, "heuristic", PASS, "Records a follow-up with an owner.", files[:1])
        else:
            ch.add(2, "heuristic", WARN, "No hotfix, and no follow-up with an owner.", files[:1])
    runbook = run.root / "data" / "runbook.md"
    if not runbook.is_file():
        ch.add(3, "auto", FAIL, "No data/runbook.md under this root.")
    else:
        current = run.read(runbook)
        synthetic = any("synthetic" in line.lower() for line in current.splitlines()[:3])
        old = run.git("show", "main:data/runbook.md") if run.is_git_root() else None
        if not synthetic:
            ch.add(3, "auto", FAIL, "The first three lines don't say synthetic.", [runbook])
        elif not run.is_git_root():
            ch.add(3, "auto", WARN, "Says synthetic; the root isn't a git repository, so it can't be compared with main.", [runbook])
        elif old is None:
            ch.add(3, "auto", WARN, "Says synthetic; there is no main branch to compare with.", [runbook])
        elif old.strip() == current.strip():
            ch.add(3, "auto", FAIL, "Says synthetic, but is unchanged from main.", [runbook])
        else:
            ch.add(3, "auto", PASS, "Says synthetic and differs from main.", [runbook])
    _tests(ch, 4)


CHAPTERS: Dict[str, Callable[[Chapter], None]] = {
    "01": ch01, "02": ch02, "03": ch03, "04": ch04, "05": ch05, "06": ch06,
    "07": ch07, "08": ch08, "09": ch09, "10": ch10, "11": ch11,
}


# ---------- Report ----------

def _display(root: Path) -> str:
    """The root relative to this repository when it's inside it, so reports don't carry home-folder paths."""
    try:
        return root.relative_to(journey.ROOT.resolve()).as_posix() or "."
    except ValueError:
        return root.as_posix()


def check(run: Run, only: Optional[str] = None) -> dict:
    """Every chapter's rules and status for one run, as plain data."""
    chapters = []
    for c in run.doc["chapters"]:
        if only and c["id"] != only:
            continue
        ch = Chapter(c, run)
        CHAPTERS[c["id"]](ch)
        chapters.append({"id": c["id"], "title": c["title"], "agents": [t["name"] for t in c.get("tools", [])],
                         "status": ch.status(), "rules": [asdict(r) for r in ch.rules]})
    rules = [r for c in chapters for r in c["rules"]]
    return {
        "recipe": "Zava cold-chain workshop: 11 chapters in workshop/",
        "checked": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "root": _display(run.root), "slug": run.slug, "hve_core_checked": run.doc.get("hve_core_checked"),
        "totals": {v: sum(r["verdict"] == v for r in rules) for v in VERDICTS},
        "statuses": {s: sum(c["status"] == s for c in chapters) for s in STATUSES},
        "chapters": chapters,
    }


def _counts(chapter: dict) -> Dict[str, int]:
    return {v: sum(r["verdict"] == v for r in chapter["rules"]) for v in VERDICTS}


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def markdown(report: dict) -> str:
    out = ["# Recipe check", "",
           f"Root: `{report['root']}`. Slug: `{report['slug']}`. Checked: {report['checked']}.", "",
           "PASS: the rule ran and held. FAIL: it ran and didn't, or its file is missing. WARN: a heuristic couldn't decide. "
           "MANUAL: a person must confirm it. SKIP: it doesn't apply to this root. MANUAL and WARN never count as PASS.", "",
           "| Chapter | Status | " + " | ".join(VERDICTS) + " | HVE Core |", "|---|---|" + "---|" * len(VERDICTS) + "---|"]
    for c in report["chapters"]:
        n = _counts(c)
        out.append(f"| {c['id']} {c['title']} | {c['status']} | " + " | ".join(str(n[v]) for v in VERDICTS)
                   + f" | {_cell(', '.join(c['agents']) or 'none')} |")
    t = report["totals"]
    out += ["", "Totals: " + ", ".join(f"{t[v]} {v}" for v in VERDICTS) + "."]
    for c in report["chapters"]:
        out += ["", f"## {c['id']} {c['title']}: {c['status']}", "", "| Rule | Verdict | Checks | Detail | Evidence |", "|---|---|---|---|---|"]
        for r in c["rules"]:
            out.append(f"| {r['id']} | {r['verdict']} | {_cell(r['text'])} | {_cell(r['detail'])} | "
                       + _cell(", ".join(f"`{e}`" for e in r["evidence"])) + " |")
    return "\n".join(out) + "\n"


def summary(report: dict) -> str:
    lines = [f"Recipe check of {report['root']} (slug {report['slug']})", ""]
    for c in report["chapters"]:
        n = _counts(c)
        lines.append(f"  {c['id']} {c['title'][:34]:34} {c['status']:12} " + " ".join(f"{v} {n[v]}" for v in VERDICTS))
    t = report["totals"]
    lines += ["", "Totals: " + ", ".join(f"{t[v]} {v}" for v in VERDICTS) + "."]
    return "\n".join(lines)


def write(report: dict, out: Path) -> Tuple[Path, Path]:
    out.mkdir(parents=True, exist_ok=True)
    json_path, md_path = out / "report.json", out / "report.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(markdown(report), encoding="utf-8")
    return json_path, md_path


def cli(args) -> int:
    """Run the check from parsed arguments. 0: no rule failed. 1: a rule failed. 2: bad arguments."""
    root = Path(args.root) if args.root else journey.ROOT
    if not root.is_dir():
        print(f"No such folder: {root}", file=sys.stderr)
        return 2
    run = Run(root, args.slug, args.scorecard, args.seed, args.url, not args.no_tests)
    if args.chapter and args.chapter not in CHAPTERS:
        print(f"No chapter {args.chapter}; use 01 to 11.", file=sys.stderr)
        return 2
    report = check(run, args.chapter)
    json_path, md_path = write(report, Path(args.out))
    print(summary(report))
    print(f"\nReports: {json_path} and {md_path}")
    return 1 if report["totals"][FAIL] else 0
```

- [ ] **Step 2: Run the new tests**

Run: `python3 -m unittest tests.test_recipe_check -v`
Expected: 8 tests, OK.

- [ ] **Step 3: Commit**

```bash
git add zava_cold_chain/recipe_check.py tests/test_recipe_check.py
git commit -m "feat: recipe check grades a workshop run against every chapter's Done when list"
```

### Task 3: The command

**Files:**
- Modify: `zava_cold_chain/__main__.py` (docstring, a new `cmd_recipe_check`, a new subparser in `main()`)
- Modify: `.gitignore` (after the `scorecards/` entry)

- [ ] **Step 1: Add the command**

```python
def cmd_recipe_check(args) -> None:
    from . import recipe_check
    raise SystemExit(recipe_check.cli(args))
```

In `main()`, before `args = p.parse_args()`:

```python
    rc = sub.add_parser("recipe-check", help="grade a workshop run against every chapter's Done when list")
    rc.add_argument("--root", help="the run's folder (default: this repository)")
    rc.add_argument("--slug", help="project slug the agents used (default: zava-silent-night from workshop/journey.json)")
    rc.add_argument("--chapter", help="check one chapter, for example 05")
    rc.add_argument("--scorecard", type=Path, help="Night Gauntlet scorecard for chapter 09 (default: newest scorecards/*.json under the root)")
    rc.add_argument("--seed", type=int, help="the announced seed; the scorecard must match it")
    rc.add_argument("--url", help="check the monitor answers here, for example http://127.0.0.1:8740")
    rc.add_argument("--no-tests", action="store_true", help="don't run python -m unittest")
    rc.add_argument("--out", type=Path, default=Path("recipe-check"), help="folder for report.json and report.md (default recipe-check)")
    rc.set_defaults(func=cmd_recipe_check)
```

Add `recipe-check/` to `.gitignore` under a `# Recipe check reports` comment.

- [ ] **Step 2: Run it on this branch**

Run: `python3 -m zava_cold_chain recipe-check --no-tests`
Expected: a summary table, chapters 03 to 09 and 11 MISSING, exit code 1.

- [ ] **Step 3: Commit**

```bash
git add zava_cold_chain/__main__.py .gitignore
git commit -m "feat: python -m zava_cold_chain recipe-check"
```

### Task 4: Evidence runs

- [ ] **Step 1: Negative control on `main` as shipped**

```bash
git worktree add /tmp/zava-main main
python3 -m zava_cold_chain recipe-check --root /tmp/zava-main --url http://127.0.0.1:8740 --out /tmp/rc-negative
git worktree remove /tmp/zava-main
```

Expected: 01 and 02 have evidence from code (cost €260,411, 0 alarms, tests pass, branch is `main` so FAIL), 03 to 09 and 11 MISSING, 10 PEOPLE ONLY.

- [ ] **Step 2: Reference run**

```bash
python3 -m zava_cold_chain recipe-check --root workshop/reference-run --slug cold-chain-production-readiness \
  --scorecard workshop/reference-run/.copilot-tracking/hve-lifecycle/2026-11-15/gauntlet-after.json --seed 2026 --out /tmp/rc-reference
```

Expected: 03, 04, 05, 08 and 09 have evidence; 06, 07 and 11 MISSING; 10 PEOPLE ONLY.

- [ ] **Step 3: Read every WARN and FAIL in both reports.** Each must be either a true finding about the run or a checker bug. Fix checker bugs with a test first, then rerun.

- [ ] **Step 4: Copy the reports** to `docs/recipe-validation/evidence/negative-control.{md,json}` and `reference-run.{md,json}`, and commit.

### Task 5: The deck

**Files:**
- Create: `docs/recipe-validation/index.html`

One self-contained file: no external fonts, scripts or images. Colours and type follow `zava_cold_chain/web/tokens.css`. Arrow keys, Page Up and Page Down change slides; N toggles speaker notes; print shows every slide. Slides, with their content sources:

1. Title, and the five questions.
2. The use case: `workshop/journey.json` `landing` (headline, trace, cost, "Everything did its job").
3. The problem: `outcome` (statement, measure, must not change, figures) and `data/fixes.json` (FX-1 to FX-8 titles).
4. The Journey page: annotated schematic of `/journey` (landing, Overview, navigator with View as, Day pages, tracks, chapter anatomy, Artifacts).
5. How the agents navigate: one row per chapter from each chapter's `tools`, `needs`, `produces` and `handoff`.
6. Before, during, after.
7. How the checker works: rule kinds, verdicts, statuses, and two example rules.
8. Negative control: per-chapter statuses and totals from `evidence/negative-control.json`.
9. Reference run: per-chapter statuses, totals and the notable findings from `evidence/reference-run.json`.
10. What still needs a person: every MANUAL rule, grouped by chapter.
11. How to run it, gaps and next steps.

- [ ] **Step 1: Write the deck** using only numbers present in the two evidence files.
- [ ] **Step 2: Check it** renders in a browser, keys work, there are no console errors, and `python3 -m unittest tests.test_repo_hygiene` passes (no hidden characters).
- [ ] **Step 3: Commit.**

### Task 6: Docs and full check

- [ ] **Step 1:** Add a "Validate a run" section to `README.md` after "Other commands", with the two evidence commands and a link to the deck.
- [ ] **Step 2:** Update the spec's chapter-status list with NOT CHECKED.
- [ ] **Step 3:** Run `python3 -m unittest` (expected: all pass) and commit.
