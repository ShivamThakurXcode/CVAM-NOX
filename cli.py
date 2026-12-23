from __future__ import annotations
import argparse, sys
from unlockd import runner, report
from unlockd.ledger import Ledger


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="unlockd")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("probe", help="collect facts only, no mutation")
    sp.add_argument("--serial", required=True)

    ss = sub.add_parser("start", help="full run")
    ss.add_argument("--serial", required=True)
    ss.add_argument("--keep-data", action="store_true")
    ss.add_argument("--allow-wipe", action="store_true")
    ss.add_argument("--screen-dead", action="store_true")
    ss.add_argument("--yes", action="store_true")

    sr = sub.add_parser("resume")
    sr.add_argument("--run", type=int, required=True)

    rr = sub.add_parser("report")
    rr.add_argument("--run", type=int, required=True)
    rr.add_argument("--json", action="store_true")

    a = p.parse_args(argv)
    led = Ledger()
    if not led.integrity_check():
        print("ledger corrupt; transcript log preserved", file=sys.stderr)
        return 2

    if a.cmd == "probe":
        print(runner.probe_only(led, a.serial))
        return 0
    if a.cmd == "start":
        if a.keep_data and a.allow_wipe:
            print("choose one of --keep-data / --allow-wipe", file=sys.stderr)
            return 2
        return runner.start(led, a.serial, a.keep_data, a.allow_wipe,
                            a.screen_dead, a.yes)
    if a.cmd == "resume":
        return runner.resume(led, a.run)
    if a.cmd == "report":
        print(report.render(led, a.run, a.json))
        return 0
    return 0