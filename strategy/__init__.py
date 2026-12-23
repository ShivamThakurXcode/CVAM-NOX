from __future__ import annotations
from dataclasses import dataclass, field
from typing import Iterator
from unlockd.ledger import Ledger
from unlockd.models import Facts, Step


@dataclass
class Context:
    facts: Facts
    ledger: Ledger
    run_id: int
    allow_wipe: bool
    keep_data: bool
    screen_dead: bool
    log: object
    extra: dict = field(default_factory=dict)


class Strategy:
    destructive = False

    def __init__(self, ctx: Context):
        self.ctx = ctx

    def applicable(self) -> bool:
        return True

    def plan(self) -> Iterator[Step]:
        raise NotImplementedError