from __future__ import annotations


def read_screen(png_path: str) -> str:
    try:
        import pytesseract
        from PIL import Image
        return pytesseract.image_to_string(Image.open(png_path))
    except Exception:
        return ""


def lockout_from_text(text: str) -> int:
    import re
    m = re.search(r"(\d+) (second|minute)", text, re.I)
    if not m:
        return 0
    n = int(m.group(1))
    return n * 60 if m.group(2).lower().startswith("min") else n