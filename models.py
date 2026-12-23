from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


class Platform(str, Enum):
    ANDROID = "android"
    IOS = "ios"
    UNKNOWN = "unknown"


class State(str, Enum):
    S0_UNREACHABLE = "S0_UNREACHABLE"
    S1_ADB = "S1_ADB"
    S2_UNAUTHORIZED = "S2_UNAUTHORIZED"
    S3_HID = "S3_HID"
    S4_UNLOCKED = "S4_UNLOCKED"
    S5_LOCKED_FASTBOOT = "S5_LOCKED_FASTBOOT"
    S6_CUSTOM_RECOVERY = "S6_CUSTOM_RECOVERY"
    S7_STOCK_RECOVERY = "S7_STOCK_RECOVERY"
    S8_DFU = "S8_DFU"
    S9_ACTIVATION = "S9_ACTIVATION"
    S10_MDM = "S10_MDM"
    S11_SAMSUNG_RLOCK = "S11_SAMSUNG_RLOCK"
    S12_USB_RESTRICTED = "S12_USB_RESTRICTED"
    S13_CHECKM8 = "S13_CHECKM8"
    S14_ONLINE_IOS = "S14_ONLINE_IOS"
    S15_SCREEN_DEAD = "S15_SCREEN_DEAD"
    S16_PORT_DEAD = "S16_PORT_DEAD"
    S17_UNSOLVABLE = "S17_UNSOLVABLE"


class Outcome(str, Enum):
    RECOVERED = "recovered"
    RECOVERED_DATA_LOST = "recovered_data_lost"
    BLOCKED_ACTIVATION = "blocked_activation"
    BLOCKED_MDM = "blocked_mdm"
    BLOCKED_NO_ACCOUNT = "blocked_no_account"
    BLOCKED_HARDWARE = "blocked_hardware"
    ABORTED = "aborted"


class StepResult(str, Enum):
    OK = "ok"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Facts:
    serial: str = ""
    platform: Platform = Platform.UNKNOWN
    build: str = ""
    bootloader: str = "unknown"      # locked | unlocked | unknown
    adb: str = "none"                # authorized | unauthorized | none
    recovery: str = "none"           # custom | stock | none
    dfu: bool = False
    activation_screen: bool = False
    usb_restricted: bool = False
    chip_ordinal: int = 99
    mdm_enrolled: bool = False
    samsung_rlock: bool = False
    battery_pct: int = 100
    screen_readable: bool = True
    language: str = "en"
    evidence: dict = field(default_factory=dict)


@dataclass
class Classification:
    state: State
    confidence: float
    evidence: dict = field(default_factory=dict)


@dataclass
class Step:
    name: str
    do: Callable[[], None]
    expect: Callable[[], bool]
    timeout: float = 30.0
    retries: int = 2
    rollback: Callable[[], None] | None = None
    destructive: bool = False