from __future__ import annotations
from unlockd.models import Step
from unlockd.strategy import Strategy
from unlockd.transports import adb, fastboot


class FastbootUnlock(Strategy):
    destructive = True

    def plan(self):
        yield Step("unlock bootloader", fastboot.unlock, fastboot.unlocked,
                   timeout=60, retries=0)


class StockReset(Strategy):
    destructive = True

    def plan(self):
        yield Step("fastboot -w", fastboot.wipe,
                   lambda: True, timeout=180, retries=1)
        yield Step("reboot", lambda: fastboot._run("reboot"),
                   lambda: True, timeout=60)


class RecoveryExtract(Strategy):
    def plan(self):
        serial = self.ctx.facts.serial
        yield Step("mount data",
                   lambda: adb.sh(serial, "mount", "/data"),
                   lambda: True, timeout=30, retries=1)