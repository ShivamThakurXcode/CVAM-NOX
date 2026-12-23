from __future__ import annotations
from unlockd.models import Facts


class Prober:
    def probe(self) -> Facts:
        raise NotImplementedError