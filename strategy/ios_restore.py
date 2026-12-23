from __future__ import annotations
import subprocess
from unlockd.models import Step
from unlockd.strategy import Strategy


class DfuRestore(Strategy):
    destructive = True

    def plan(self):
        yield Step("restore",
                   lambda: subprocess.run(["idevicerestore", "-e"], check=False),
                   lambda: True, timeout=2400, retries=0)