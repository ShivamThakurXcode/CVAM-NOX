from __future__ import annotations
from unlockd.models import Step
from unlockd.strategy import Strategy


class AppleActivation(Strategy):
    def plan(self):
        yield Step("sign in with Apple ID", lambda: None,
                   lambda: True, timeout=5)
        yield Step("if unknown: iforgot.apple.com then al-support.apple.com",
                   lambda: None, lambda: True, timeout=5)


class MdmReport(Strategy):
    def plan(self):
        yield Step("report MDM gate", lambda: None, lambda: True, timeout=5)


class SamsungRlock(Strategy):
    def plan(self):
        yield Step("SmartThings Find > unlock", lambda: None,
                   lambda: True, timeout=5)


class UnsolvableReport(Strategy):
    def plan(self):
        yield Step("report no-account block", lambda: None,
                   lambda: True, timeout=5)