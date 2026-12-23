from __future__ import annotations
from unlockd.models import Facts, Platform
from unlockd.probe.base import Prober
from unlockd.transports import idevice, usbmux


class IosProber(Prober):
    def __init__(self, udid: str):
        self.udid = udid

    def probe(self) -> Facts:
        f = Facts(serial=self.udid, platform=Platform.IOS)
        f.dfu = usbmux.in_dfu(self.udid)
        if idevice.present():
            f.usb_restricted = idevice.restricted()
            f.chip_ordinal = idevice.chip_ordinal()
        return f