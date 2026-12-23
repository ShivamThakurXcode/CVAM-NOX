from __future__ import annotations
from unlockd.models import Facts, Platform
from unlockd.probe.base import Prober
from unlockd.transports import adb, fastboot


class AndroidProber(Prober):
    def __init__(self, serial: str):
        self.serial = serial

    def probe(self) -> Facts:
        f = Facts(serial=self.serial, platform=Platform.ANDROID)
        f.bootloader = "unlocked" if fastboot.unlocked() else (
            "locked" if fastboot.reachable() else "unknown")
        if adb.authorized(self.serial):
            f.adb = "authorized"
            f.build = adb.getprop(self.serial, "ro.build.display.id")
            f.battery_pct = adb.battery_pct(self.serial)
            f.mdm_enrolled = "device_owner" in adb.sh(self.serial, "dumpsys", "device_policy")
            f.samsung_rlock = "reactivation" in adb.sh(
                self.serial, "dumpsys", "knox", "custom").lower()
        elif adb.unauthorized(self.serial):
            f.adb = "unauthorized"
        return f