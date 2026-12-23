from __future__ import annotations
import subprocess


def _run(*a) -> str:
    try:
        return subprocess.run(["fastboot", *a], capture_output=True,
                              text=True, timeout=25).stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def reachable() -> bool:
    return "fastboot" in _run("devices")


def device_info() -> str:
    return _run("oem", "device-info") + _run("getvar", "unlocked")


def unlocked() -> bool:
    return "unlocked: yes" in device_info().lower()


def wipe() -> None:
    _run("-w")


def unlock() -> str:
    return _run("flashing", "unlock")