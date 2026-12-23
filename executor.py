from __future__ import annotations
import time
from dataclasses import dataclass
from unlockd.models import Step, StepResult


def wait_for(pred, timeout: float, interval: float = 0.4) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if pred():
                return True
        except Exception:
            pass
        time.sleep(interval)
    return False


@dataclass
class ExecResult:
    step: str
    result: StepResult
    detail: str = ""


def run_step(step: Step, log) -> ExecResult:
    last = ""
    for attempt in range(step.retries + 1):
        log("info", f"do: {step.name} (try {attempt + 1})")
        try:
            step.do()
        except Exception as exc:
            last = f"do raised {exc!r}"
            log("warn", last)
            continue
        if wait_for(step.expect, step.timeout):
            log("ok", f"expect verified: {step.name}")
            return ExecResult(step.name, StepResult.OK)
        last = f"expect not met within {step.timeout}s"
        log("warn", last)
    if step.rollback:
        try:
            step.rollback()
            log("info", f"rolled back {step.name}")
        except Exception as exc:
            log("error", f"rollback failed: {exc!r}")
    return ExecResult(step.name, StepResult.FAILED, last)