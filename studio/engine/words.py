"""The words of a picture, with the exact box of the ink of each line.

Chosen at run time: the text reader of macOS (Vision) when this machine has it, otherwise RapidOCR (ONNX),
so the same code runs on Linux. Returns [{"t": text, "c": confidence, "box": [x0, y0, x1, y1] in pixels}]."""
import os
import sys
from functools import lru_cache

MIN_WORDS_MAC = 4      # a macOS reading with fewer lines is read again with RapidOCR


@lru_cache(maxsize=1)
def mac_reader_exists():
    if sys.platform != "darwin" or os.environ.get("STUDIO_OCR") == "rapidocr":
        return False
    try:
        import Foundation  # noqa: F401  (only to see that they load)
        import Vision  # noqa: F401
        return True
    except ImportError:
        return False


def read_words(image):
    if mac_reader_exists():
        from .pixels import ocr_mac
        try:
            found = [w for w in ocr_mac.read(image) if len(w["t"]) > 1]
        except Exception:
            found = []
        if len(found) >= MIN_WORDS_MAC:
            return found
    from .pixels import parse
    return parse.words(image)


def reader_name():
    return "macos-vision" if mac_reader_exists() else "rapidocr"
