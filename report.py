from __future__ import annotations
import json

NEXT = {
    "blocked_activation": "obtain Apple proof of purchase, contact support",
    "blocked_mdm": "contact the IT department for enrolment credentials",
    "blocked_no_account": "recover the Google/Apple account or use proof of purchase",
    "blocked_hardware": "charge battery, replace cable/port, retry",
    "aborted": "re-run with unlockd resume --run <id>",
}


def summarize_facts(f, c) -> str:
    return (f"serial={f.serial} platform={f.platform.value} "
            f"state={c.state.value} confidence={c.confidence:.2f} "
            f"evidence={c.evidence}")


def render(led, run: int, as_json: bool) -> str:
    row = led.db.execute("SELECT * FROM runs WHERE id=?", (run,)).fetchone()
    if not row:
        return "no such run"
    lines = [f"{r['ts']} {r['level']:<5} {r['msg']}" for r in led.transcript(run)]
    doc = {
        "run": run, "serial": row["serial"], "outcome": row["outcome"],
        "final_state": row["final_state"],
        "next_action": NEXT.get(row["outcome"] or "", "none"),
        "transcript": lines,
    }
    return json.dumps(doc, indent=2) if as_json else (
        f"outcome: {row['outcome']}\nstate: {row['final_state']}\n"
        f"next: {doc['next_action']}\n\n" + "\n".join(lines))