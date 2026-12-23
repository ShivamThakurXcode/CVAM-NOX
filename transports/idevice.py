from __future__ import annotations
import subprocess


def _run(*a) -> str:
    try:
        return subprocess.run(["ideviceinfo", *a], capture_output=True,
                              text=True, timeout=20).stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def present() -> bool:
    return bool(_run())


def restricted() -> bool:
    out = _run()
    return bool(out) and "PasswordProtected" in out


def product_type() -> str:
    for line in _run().splitlines():
        if line.startswith("ProductType"):
            return line.split(":", 1)[1].strip()
    return ""


CHIP = {"iPhone10,": 11, "iPhone11,": 12, "iPhone12,": 13,
        "iPhone13,": 14, "iPhone14,": 15, "iPhone15,": 16}


def chip_ordinal() -> int:
    pt = product_type()
    for prefix, n in CHIP.items():
        if pt.startswith(prefix):
            return n
    return 99