from __future__ import annotations

MIN_BATTERY = 15
STOP_NO_WIPE = 8
STOP_WIPE = 9


class Guard:
    def __init__(self, ledger, run_id: int, allow_wipe: bool):
        self.ledger, self.run_id, self.allow_wipe = ledger, run_id, allow_wipe

    def check_battery(self, pct: int) -> str | None:
        if pct < MIN_BATTERY:
            return f"battery {pct}% below {MIN_BATTERY}%"
        return None

    def should_halt(self) -> str | None:
        n = self.ledger.consecutive_failures(self.run_id)
        limit = STOP_WIPE if self.allow_wipe else STOP_NO_WIPE
        if n >= limit:
            return (f"{n} consecutive failures; wipe point is 10 "
                    f"(allow_wipe={self.allow_wipe})")
        return None