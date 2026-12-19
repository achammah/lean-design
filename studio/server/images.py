"""Picture intake: size limit, bomb guard, one clean RGB picture; and the annotated picture for agents."""
from __future__ import annotations

import base64
import binascii
import io
import warnings
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import config

Image.MAX_IMAGE_PIXELS = config.MAX_PIXELS
ALLOWED = {"JPEG", "PNG", "WEBP", "GIF", "BMP", "TIFF"}


class PictureError(ValueError):
    """The message is a plain sentence for the person or the agent."""


def decode_base64(s: str) -> bytes:
    if not isinstance(s, str) or not s.strip():
        raise PictureError("The picture is empty. Send the screenshot as base64 text.")
    s = s.strip()
    if s.startswith("data:") and "," in s:
        s = s.split(",", 1)[1]
    if len(s) > config.MAX_BYTES * 4 // 3 + 16:
        raise PictureError("The picture is larger than 25 MB. Save it smaller, for example as a JPEG of 2000 pixels wide.")
    try:
        return base64.b64decode(s, validate=False)
    except (binascii.Error, ValueError):
        raise PictureError("The picture is not valid base64 text. Send the bytes of a PNG or JPEG file encoded as base64.") from None


def prepare(data: bytes) -> Image.Image:
    """Bytes of any common picture format -> RGB image, at most 2000 px wide."""
    if not data:
        raise PictureError("The picture is empty. Send a PNG or JPEG screenshot.")
    if len(data) > config.MAX_BYTES:
        raise PictureError("The picture is larger than 25 MB. Save it smaller, for example as a JPEG of 2000 pixels wide.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            im = Image.open(io.BytesIO(data))
            if im.format not in ALLOWED:
                raise PictureError("This file is not a picture the studio can read. Send a PNG, JPEG or WebP screenshot.")
            w, h = im.size
            if w * h > config.MAX_PIXELS:
                raise PictureError("The picture has too many pixels (more than 100 million). Send a normal screenshot.")
            if w < 16 or h < 16:
                raise PictureError("The picture is too small to be a screen. Send a screenshot at least 16 pixels wide and high.")
            im.load()
    except PictureError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise PictureError("The picture has too many pixels (more than 100 million). Send a normal screenshot.") from None
    except Exception:
        raise PictureError("This file is not a picture the studio can read. Send a PNG, JPEG or WebP screenshot.") from None
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.getchannel("A"))
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > config.MAX_WIDTH:
        im = im.resize((config.MAX_WIDTH, round(im.height * config.MAX_WIDTH / im.width)), Image.LANCZOS)
    return im


def read_path(path: str) -> bytes:
    """Local mode only. A picture file, nothing else."""
    p = Path(str(path)).expanduser()
    try:
        p = p.resolve(strict=True)
    except (OSError, RuntimeError):
        raise PictureError("No file at that path. Give the full path of a screenshot on the machine where the studio runs.") from None
    if not p.is_file() or p.suffix.lower() not in config.PICTURE_SUFFIXES:
        raise PictureError("That path is not a picture file. Give a .png, .jpg or .webp screenshot.")
    if p.stat().st_size > config.MAX_BYTES:
        raise PictureError("The picture is larger than 25 MB. Save it smaller, for example as a JPEG of 2000 pixels wide.")
    return p.read_bytes()


def jpeg(im: Image.Image, width: int | None = None, quality: int = 88) -> bytes:
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True)
    return buf.getvalue()


_PALETTE = [(220, 38, 38), (37, 99, 235), (5, 150, 105), (217, 119, 6), (147, 51, 234), (219, 39, 119), (8, 145, 178), (101, 163, 13)]


def annotate(im: Image.Image, assessment: dict, width: int = 1400) -> bytes:
    """The picture with each frame boxed and numbered as in assessment["frames"][i]["id"]."""
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    try:
        font = ImageFont.load_default(size=max(12, im.width // 70))
    except TypeError:  # older Pillow
        font = ImageFont.load_default()
    W, H = im.size
    for f in assessment.get("frames", []):
        c = _PALETTE[int(f["id"]) % len(_PALETTE)]
        x0, y0, x1, y1 = f["box"][0] * W, f["box"][1] * H, f["box"][2] * W, f["box"][3] * H
        d.rectangle([x0, y0, x1, y1], outline=c + (255,), width=3, fill=c + (22,))
        label = f'{f["id"]} {f.get("name") or f.get("kind", "")}'
        tw = d.textlength(label, font=font)
        th = font.size + 6 if hasattr(font, "size") else 16
        d.rectangle([x0, y0, x0 + tw + 10, y0 + th], fill=c + (235,))
        d.text((x0 + 5, y0 + 2), label, fill=(255, 255, 255, 255), font=font)
    return jpeg(im, quality=82)
