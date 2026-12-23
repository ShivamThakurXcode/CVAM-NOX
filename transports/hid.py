from __future__ import annotations
import os, time

DEV = "/dev/hidg0"
KEYS = {"0": 0x27, "1": 0x1E, "2": 0x1F, "3": 0x20, "4": 0x21,
        "5": 0x22, "6": 0x23, "7": 0x24, "8": 0x25, "9": 0x26,
        "a": 0x04, "b": 0x05, "c": 0x06, "d": 0x07, "e": 0x08,
        "f": 0x09, "g": 0x0A, "h": 0x0B, "i": 0x0C, "j": 0x0D,
        "k": 0x0E, "l": 0x0F, "m": 0x10, "n": 0x11, "o": 0x12,
        "p": 0x13, "q": 0x14, "r": 0x15, "s": 0x16, "t": 0x17,
        "u": 0x18, "v": 0x19, "w": 0x1A, "x": 0x1B, "y": 0x1C,
        "z": 0x1D}
ENTER, BACKSPACE = 0x28, 0x2A
SHIFT = 0x02


def available() -> bool:
    return os.path.exists(DEV)


class Hid:
    def __init__(self, hold=0.02, gap=0.05, settle=1.2):
        self.fd = os.open(DEV, os.O_RDWR)
        self.hold, self.gap, self.settle = hold, gap, settle

    def tap(self, kc, shift=False):
        os.write(self.fd, bytes([SHIFT if shift else 0, 0, kc, 0, 0, 0, 0, 0]))
        time.sleep(self.hold)
        os.write(self.fd, bytes(8))
        time.sleep(self.gap)

    def type(self, text: str):
        for ch in text:
            self.tap(KEYS[ch.lower()], shift=ch.isupper())
        time.sleep(self.settle)
        self.tap(ENTER)

    def close(self):
        os.close(self.fd)