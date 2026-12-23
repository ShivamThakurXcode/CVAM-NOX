from __future__ import annotations
import subprocess


def devices() -> list[str]:
    try:
        out = subprocess.run(["idevice_id", "-l"], capture_output=True,
                             text=True, timeout=10).stdout
        return [l.strip() for l in out.splitlines() if l.strip()]
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []


def in_dfu(udid: str) -> bool:
    try:
        out = subprocess.run(["irecovery", "-q"], capture_output=True,
                             text=True, timeout=10).stdout
        return "DFU" in out or "Recovery" in out
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False