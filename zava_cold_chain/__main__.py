# Copyright (c) Microsoft Corporation.
# Licensed under the MIT license.
"""Command line: python3 -m zava_cold_chain check | serve | replay <night> | nights | gauntlet | recipe-check"""
from __future__ import annotations

import argparse
import json
import webbrowser
from pathlib import Path

from .simulator import available_nights, clock, run_night


def cmd_serve(args) -> None:
    from .server import serve
    httpd = serve(args.port, args.night, args.speed, args.scorecards)
    url = f"http://127.0.0.1:{args.port}/"
    print("Zava Cold Chain Monitor is running. Open these links in any browser:\n"
          f"  Workshop Journey  {url}journey\n"
          f"  Dashboard         {url}\n"
          f"Night: {args.night}. Keep this window open while you work; press Ctrl+C to stop.", flush=True)
    if args.open:
        webbrowser.open(url + "journey")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


def cmd_replay(args) -> None:
    w = run_night(args.night)
    print(f"Night: {w.night}. {w.description}\n")
    print(f"{'case':14} {'peak °C':>8} {'08:00 °C':>9}  above limit at 08:00")
    for cid, case in w.cases.items():
        peak = max(r["temp"] for r in w.store.history(cid))
        print(f"{cid:14} {peak:8.1f} {case.temp:9.1f}  {'YES' if case.temp > case.limit else ''}")
    alarms = w.store.alarms()
    print(f"\nAlarms: {len(alarms)}")
    for a in alarms:
        print(f"  {clock(a['t'])}  {a['rule']}  {a['message']}")


def cmd_gauntlet(args) -> None:
    from . import gauntlet
    team = "baseline" if args.baseline else args.team
    card = gauntlet.run(args.seed, args.hidden, team, (args.fixes or "").split(","))
    out = args.out or Path("scorecards") / f"{gauntlet.slug(team)}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(gauntlet.summary(card))
    print(f"\nScorecard written to {out}. Give it to your trainer for the leaderboard.")


def cmd_check(args) -> None:
    from . import setup_check
    raise SystemExit(setup_check.cli(args))


def cmd_recipe_check(args) -> None:
    from . import recipe_check
    raise SystemExit(recipe_check.cli(args))


def main() -> None:
    p = argparse.ArgumentParser(prog="python -m zava_cold_chain", description="Zava cold-chain monitoring scenario (fictitious, local only)")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check this laptop is ready for the workshop, with a fix for anything that fails")
    c.add_argument("--no-tests", action="store_true", help="skip running the tests")
    c.set_defaults(func=cmd_check)
    s = sub.add_parser("serve", help="start the dashboard on 127.0.0.1")
    s.add_argument("--port", type=int, default=8740)
    s.add_argument("--night", default="normal", choices=available_nights())
    s.add_argument("--speed", type=float, default=10.0, help="simulated minutes per second (default 10)")
    s.add_argument("--open", action="store_true", help="also open the Workshop Journey in your default browser")
    s.add_argument("--no-browser", action="store_true", help=argparse.SUPPRESS)  # the default now; kept so older commands still work
    s.add_argument("--scorecards", type=Path, default=Path("scorecards"), help="folder the leaderboard reads scorecards from")
    s.set_defaults(func=cmd_serve)
    r = sub.add_parser("replay", help="run a whole night instantly and print a summary")
    r.add_argument("night", choices=available_nights())
    r.set_defaults(func=cmd_replay)
    n = sub.add_parser("nights", help="list the nights you can replay")
    n.set_defaults(func=lambda a: print("\n".join(available_nights())))
    g = sub.add_parser("gauntlet", help="score this code across every night, including hidden ones, and write a scorecard")
    g.add_argument("--seed", type=int, default=2026, help="the trainer's seed for the hidden nights (default 2026)")
    g.add_argument("--hidden", type=int, default=5, help="how many hidden nights to generate (default 5)")
    g.add_argument("--team", default="this computer", help="your table's name, as it should appear on the leaderboard")
    g.add_argument("--fixes", default="", help="the fixes your table built, for example FX-1,FX-6 (see data/fixes.json)")
    g.add_argument("--baseline", action="store_true", help="trainer only: score the untouched code as the baseline")
    g.add_argument("--out", type=Path, help="where to write the scorecard (default scorecards/<team>.json)")
    g.set_defaults(func=cmd_gauntlet)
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
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
