from __future__ import annotations
from unlockd.models import Classification, Facts, Platform, State

PROOF_OF_PURCHASE = "obtain proof of purchase (receipt) and contact vendor support"


def classify(f: Facts) -> Classification:
    if f.platform == Platform.UNKNOWN:
        return Classification(State.S0_UNREACHABLE, 0.3, {"reason": "no enumeration"})
    if f.platform == Platform.IOS:
        if f.dfu:
            return Classification(State.S8_DFU, 0.99)
        if f.activation_screen:
            return Classification(State.S9_ACTIVATION, 0.95)
        if f.usb_restricted:
            return Classification(State.S12_USB_RESTRICTED, 0.9)
        if f.chip_ordinal <= 11:
            return Classification(State.S13_CHECKM8, 0.9,
                                  {"chip": f.chip_ordinal})
        return Classification(State.S14_ONLINE_IOS, 0.8)
    if f.mdm_enrolled:
        return Classification(State.S10_MDM, 0.9)
    if f.bootloader == "unlocked":
        return Classification(State.S4_UNLOCKED, 0.99)
    if f.adb == "authorized":
        return Classification(State.S1_ADB, 0.99)
    if f.adb == "unauthorized":
        return Classification(State.S2_UNAUTHORIZED, 0.95)
    if f.recovery == "custom":
        return Classification(State.S6_CUSTOM_RECOVERY, 0.95)
    if f.recovery == "stock":
        return Classification(State.S7_STOCK_RECOVERY, 0.9)
    if f.samsung_rlock:
        return Classification(State.S11_SAMSUNG_RLOCK, 0.85)
    if f.bootloader == "locked":
        return Classification(State.S5_LOCKED_FASTBOOT, 0.85)
    if not f.screen_readable:
        return Classification(State.S15_SCREEN_DEAD, 0.7)
    return Classification(State.S3_HID, 0.6)