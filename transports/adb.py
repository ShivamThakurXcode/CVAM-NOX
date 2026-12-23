from __future__ import annotations
import re, subprocess


def _run(*args, timeout=15) -> str:
    try:
        p = subprocess.run(["adb", *args], capture_output=True,
                           text=True, timeout=timeout)
        return p.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def authorized(serial: str) -> bool:
    for line in _run("devices").splitlines():
        if line.startswith(serial) and "unauthorized" not in line:
            return True
    return False


def unauthorized(serial: str) -> bool:
    return "unauthorized" in _run("devices")


def sh(serial: str, *cmd: str) -> str:
    return _run("-s", serial, "shell", *cmd)


def getprop(serial: str, key: str) -> str:
    return sh(serial, "getprop", key)


def input_text(serial: str, text: str) -> None:
    sh(serial, "input", "text", text)


def keyevent(serial: str, code: int) -> None:
    sh(serial, "input", "keyevent", str(code))


def wake(serial: str) -> None:
    keyevent(serial, 224)
    sh(serial, "input", "swipe", "540", "1800", "540", "700", "200")


def screen_xml(serial: str) -> str:
    return _run("-s", serial, "exec-out", "uiautomator", "dump", "/dev/tty", timeout=25)


def lockout_seconds(serial: str) -> int:
    xml = screen_xml(serial)
    m = re.search(r"[Tt]ry again in (\d+) (second|minute)", xml)
    if m:
        n = int(m.group(1))
        return n * 60 if m.group(2).startswith("min") else n
    if "Too many" in xml or "Security Lockout" in xml:
        return 60
    return 0


def at_launcher(serial: str) -> bool:
    xml = screen_xml(serial)
    return "com.android.launcher" in xml or "NexusLauncher" in xml


def battery_pct(serial: str) -> int:
    m = re.search(r"level: (\d+)", sh(serial, "dumpsys", "battery"))
    return int(m.group(1)) if m else 100


def fail_count(serial: str) -> int:
    m = re.search(r"failures[=:]?\s*(\d+)", sh(serial, "dumpsys", "lock_settings"))
    return int(m.group(1)) if m else 0


def root(serial: str) -> bool:
    return "uid=0" in sh(serial, "id") or "not found" not in sh(serial, "which", "su")