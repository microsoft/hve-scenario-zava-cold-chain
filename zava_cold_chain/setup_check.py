# Copyright (c) Microsoft Corporation.
# Licensed under the MIT license.
"""python3 -m zava_cold_chain check: is this laptop ready for the workshop? Every check that doesn't pass says what to do."""
from __future__ import annotations

import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from typing import Callable, List, NamedTuple, Optional, Sequence

ROOT = Path(__file__).resolve().parent.parent
CLONE_URL = "https://github.com/microsoft/hve-scenario-zava-cold-chain.git"
PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
TEST_TIMEOUT = 300
PY = "py" if sys.platform == "win32" else "python3"


class Result(NamedTuple):
    name: str
    verdict: str
    detail: str
    fix: str = ""


def python_version(info: Sequence[int] = tuple(sys.version_info[:3])) -> Result:
    v = ".".join(str(x) for x in info[:3])
    if tuple(info[:2]) >= (3, 9):
        return Result("Python 3.9 or later", PASS, f"Python {v} ({sys.executable})")
    return Result("Python 3.9 or later", FAIL, f"Python {v}",
                  f"Install Python 3.9 or later from python.org, then run `{PY} -m zava_cold_chain check` again.")


def working_folder(cwd: Path, root: Path = ROOT) -> Result:
    if cwd.resolve() == root.resolve():
        return Result("Running from the scenario folder", PASS, str(root))
    return Result("Running from the scenario folder", FAIL, f"You are in {cwd.resolve()}",
                  f'Run every command from the scenario folder: cd "{root}"')


def scenario_files(root: Path) -> Result:
    missing = [p for p in ("zava_cold_chain", "workshop/journey.json", "data", "nights", "tests") if not (root / p).exists()]
    if not missing:
        return Result("This is the cold-chain scenario", PASS, "zava_cold_chain/, workshop/, data/, nights/ and tests/ are here")
    return Result("This is the cold-chain scenario", FAIL, "Missing: " + ", ".join(missing),
                  f"This folder isn't the scenario; it may be HVE Core or a partial copy. Clone the scenario: git clone {CLONE_URL}")


def git_repo(root: Path, git: Optional[str] = shutil.which("git")) -> Result:
    if not git:
        return Result("git", FAIL, "git isn't installed", "Install git from git-scm.com. Chapter 02 needs it for your table's branch.")
    if not (root / ".git").exists():
        return Result("git", WARN, "This folder isn't a git clone, perhaps an unzipped copy",
                      f"Clone it instead, so you can make your table's branch: git clone {CLONE_URL}")
    branch = subprocess.run([git, "branch", "--show-current"], cwd=root, capture_output=True, text=True, check=False).stdout.strip()
    if not branch:
        return Result("git", WARN, "On a detached HEAD, not a branch",
                      "Chapter 02 makes your table's branch, for example: git switch -c table-3")
    if branch in ("main", "master"):
        return Result("git", WARN, f"On {branch}", "Chapter 02 makes your table's branch, for example: git switch -c table-3")
    return Result("git", PASS, f"On branch {branch}")


def port_free(port: int = 8740) -> Result:
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            return Result(f"Port {port}", WARN, "Already in use",
                          f"If the monitor is already running, use it. Otherwise start it on another port: {PY} -m zava_cold_chain serve --port {port + 1}")
    return Result(f"Port {port}", PASS, "Free for the monitor")


def tests(root: Path, runner: Callable = subprocess.run) -> Result:
    try:
        p = runner([sys.executable, "-m", "unittest"], cwd=root, capture_output=True, text=True, timeout=TEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        return Result("Tests", FAIL, f"Didn't finish in {TEST_TIMEOUT} seconds",
                      "Close other programs and run the check again. If it happens again, tell your coach.")
    out = (p.stdout or "") + (p.stderr or "")
    ran = re.search(r"Ran (\d+) tests?", out)
    if p.returncode == 0:
        return Result("Tests", PASS, f"{ran.group(1) if ran else 'All'} tests passed")
    # Python before 3.11 prints "FAIL: test_x (pkg.Class)"; 3.11 and later print "FAIL: test_x (pkg.Class.test_x)".
    failed = [f"{m.group(2)}.{m.group(1)}" for m in re.finditer(r"^(?:FAIL|ERROR): (\w+) \(([\w.]+?)(?:\.\1)?\)", out, re.M)]
    last = out.strip().splitlines()[-1] if out.strip() else "no output"
    return Result("Tests", FAIL, "Failed: " + ", ".join(failed[:5]) if failed else last,
                  f"Run `{PY} -m unittest -v` to see the error. 'No module named' means you're in the wrong folder. "
                  "Otherwise show the last 20 lines to your coach and pair with a neighbour for now.")


def run(root: Path = ROOT, cwd: Optional[Path] = None, with_tests: bool = True) -> List[Result]:
    rows = [python_version(), working_folder(cwd or Path.cwd(), root), scenario_files(root), git_repo(root), port_free()]
    if with_tests:
        rows.append(tests(root))
    return rows


def report(rows: List[Result]) -> str:
    lines = [f"{r.verdict:4}  {r.name}: {r.detail}" + (f"\n      Fix: {r.fix}" if r.fix and r.verdict != PASS else "") for r in rows]
    lines.append("\nCheck these by hand: VS Code with GitHub Copilot, and the hve-core plugin (the agent picker lists DT Coach and RPI Agent).")
    return "\n".join(lines)


def exit_code(rows: List[Result]) -> int:
    return 1 if any(r.verdict == FAIL for r in rows) else 0


def cli(args) -> int:
    rows = run(with_tests=not args.no_tests)
    print(report(rows))
    return exit_code(rows)
