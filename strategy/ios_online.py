from __future__ import annotations
from unlockd.models import Step
from unlockd.strategy import Strategy
from unlockd.strategy.android_online import digit_masks
from unlockd.transports import hid


class HidOnlineIos(Strategy):
    def plan(self):
        h = hid.Hid(settle=1.8)
        for cand in digit_masks():
            if cand in self.ctx.ledger.tried(self.ctx.run_id):
                continue
            yield Step(f"ios try {cand}", lambda c=cand: h.type(c),
                       lambda: True, timeout=15, retries=0)


class Retrust(Strategy):
    def plan(self):
        yield Step("replug", lambda: None, lambda: hid.available(),
                   timeout=30, retries=3)


class Checkm8(Strategy):
    def plan(self):
        yield Step("pwn",
                   lambda: __import__("subprocess").run(["ipwndfu", "-p"]),
                   lambda: True, timeout=120, retries=1)