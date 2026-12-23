from unlockd.models import State
from unlockd.strategy import android_offline, android_online, android_recovery
from unlockd.strategy import activation, ios_online, ios_restore

REGISTRY: dict[State, list[type]] = {
    State.S4_UNLOCKED: [android_offline.TwrpExtract, android_online.AdbOnline],
    State.S1_ADB: [android_online.AdbOnline],
    State.S2_UNAUTHORIZED: [android_online.HidAuthorize, android_online.HidOnline],
    State.S3_HID: [android_online.HidOnline],
    State.S5_LOCKED_FASTBOOT: [android_online.HidOnline, android_recovery.FastbootUnlock],
    State.S6_CUSTOM_RECOVERY: [android_recovery.RecoveryExtract],
    State.S7_STOCK_RECOVERY: [android_recovery.StockReset],
    State.S8_DFU: [ios_restore.DfuRestore],
    State.S9_ACTIVATION: [activation.AppleActivation],
    State.S10_MDM: [activation.MdmReport],
    State.S11_SAMSUNG_RLOCK: [activation.SamsungRlock],
    State.S12_USB_RESTRICTED: [ios_online.Retrust],
    State.S13_CHECKM8: [ios_online.Checkm8],
    State.S14_ONLINE_IOS: [ios_online.HidOnlineIos],
    State.S15_SCREEN_DEAD: [android_online.HidOnline],
    State.S16_PORT_DEAD: [android_online.HidOnline],
    State.S17_UNSOLVABLE: [activation.UnsolvableReport],
}


def plan_for(state: State, ctx) -> list:
    out = []
    for cls in REGISTRY.get(state, []):
        s = cls(ctx)
        if not s.applicable():
            continue
        if ctx.keep_data and s.destructive:
            continue
        out.append(s)
    return out