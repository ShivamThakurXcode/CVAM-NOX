from __future__ import annotations
import time
from unlockd import report
from unlockd.classify import classify
from unlockd.executor import run_step
from unlockd.guard import Guard
from unlockd.models import Outcome, Platform, StepResult
from unlockd.probe.android import AndroidProber
from unlockd.probe.ios import IosProber
from unlockd.strategy.registry import plan_for


def _probe(serial: str):
    if serial.count("-") >= 4 or len(serial) == 40:
        return IosProber(serial).probe()
    return AndroidProber(serial).probe()


def probe_only(led, serial: str) -> str:
    f = _probe(serial)
    c = classify(f)
    return report.summarize_facts(f, c)


def start(led, serial, keep_data, allow_wipe, screen_dead, assume_yes) -> int:
    f = _probe(serial)
    f.screen_readable = not screen_dead
    c = classify(f)
    run = led.open_run(serial, f.platform.value)
    led.fact(run, "state", c.state.value)
    led.log(run, "info", f"classified {c.state.value} @ {c.confidence:.2f}")
    print(report.summarize_facts(f, c))

    if c.confidence < 0.7 and not assume_yes:
        print("low confidence; confirm the state before continuing")

    guard = Guard(led, run, allow_wipe)
    if msg := guard.check_battery(f.battery_pct):
        print(f"halt: {msg}")
        led.close_run(run, Outcome.BLOCKED_HARDWARE.value, c.state.value)
        return 3

    for strat in plan_for(c.state, _ctx(f, led, run, keep_data, screen_dead)):
        print(f"\n== {type(strat).__name__} ==")
        for step in strat.plan():
            if msg := guard.should_halt():
                print(f"halt: {msg}")
                led.close_run(run, Outcome.ABORTED.value, c.state.value)
                return 4
            res = run_step(step, lambda lv, m: led.log(run, lv, m))
            if step.destructive:
                continue
            led.record_attempt(run, step.name, "ok" if res.result is StepResult.OK else "fail")
            if res.result is StepResult.OK and "try" in step.name:
                print(f"candidate ok: {step.name}")
                led.close_run(run, Outcome.RECOVERED.value, c.state.value)
                return 0
    led.close_run(run, Outcome.ABORTED.value, c.state.value)
    print(report.render(led, run, False))
    return 1


def _ctx(f, led, run, keep_data, screen_dead):
    from unlockd.strategy import Context
    return Context(facts=f, ledger=led, run_id=run, allow_wipe=not keep_data,
                   keep_data=keep_data, screen_dead=screen_dead,
                   log=lambda lv, m: led.log(run, lv, m))


def resume(led, run: int) -> int:
    row = led.db.execute("SELECT * FROM runs WHERE id=?", (run,)).fetchone()
    if not row:
        print("no such run")
        return 2
    return start(led, row["serial"], False, True, False, True)