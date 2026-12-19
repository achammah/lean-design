"""Share the score of a site on X: a public page and a picture card for one reading that came from a site address.

The link carries its own data: /s/<token>, where the token is a compact payload (the site's address, the host, the score, the day) in
url-safe base64, a dot, and the first 16 bytes of an HMAC-SHA256 of it under the share key, also in url-safe base64. The page is drawn
from the payload alone. The card is cached in data/shares/; when the cache is empty (a new deploy) it is drawn again from a new first
screen of the site, taken through the same guarded and pinned fetch as a site reading (shots.take), or with no picture when the site
does not answer. A signed link cannot be withdrawn.

The share key: STUDIO_SHARE_SECRET; else derived (HKDF-SHA256, a fixed label) from STUDIO_OPERATOR_TOKEN; else a random key kept in
data/shares/key (a local studio). It is never printed or logged.
"""
import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets as _rnd
import threading
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageChops, ImageDraw, ImageFont

from . import config, shots, store
from .errors import StudioError

CARD = (1200, 630)
GROUND, RAISE, TEXT, SOFT, ORANGE = (7, 8, 10), (19, 20, 25), (246, 247, 249), (170, 176, 189), (255, 110, 61)  # the studio's own greys and orange (css/room.css)
NOT_SITE = "Only the score of a site read from its address can be shared."
REDRAWS = 2        # cards drawn again from the site at once: a site fetch is slow, and each one opens a browser
REDRAW_SECONDS = 20  # one redraw is given up after this long; the card is then drawn with no picture
_redraw_slots = threading.BoundedSemaphore(REDRAWS)
_locks: dict[str, threading.Lock] = {}
_locks_guard = threading.Lock()


def _dir() -> Path:
    d = config.data_dir() / "shares"
    d.mkdir(parents=True, exist_ok=True)
    return d


def host_of(address: str) -> str:
    return (urlsplit(address or "").hostname or "")[:60]


def post_text(host: str, score: int) -> str:
    return f"{host} scores {score} of 100 on Lean Design. Score your site:"


# ================================================================== the key and the token
def _hkdf(secret: bytes, label: bytes) -> bytes:
    prk = hmac.new(b"\0" * 32, secret, hashlib.sha256).digest()  # extract (no salt)
    return hmac.new(prk, label + b"\x01", hashlib.sha256).digest()  # expand, one block of 32 bytes


def _key() -> bytes:
    explicit = os.environ.get("STUDIO_SHARE_SECRET", "").strip()
    if explicit:
        return hashlib.sha256(b"lean-design share key\0" + explicit.encode()).digest()
    op = os.environ.get("STUDIO_OPERATOR_TOKEN", "").strip()
    if op:
        return _hkdf(op.encode(), b"lean-design/share-link/v1")
    f = _dir() / "key"
    try:
        k = f.read_bytes()
        if len(k) >= 32:
            return k
    except OSError:
        pass
    k = _rnd.token_bytes(32)
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(k)
    return k


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _unb64(t: str) -> bytes:
    return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))


def _sign(body: str) -> str:
    return _b64(hmac.new(_key(), body.encode(), hashlib.sha256).digest()[:16])


def make_token(address: str, host: str, score: int, day: str) -> str:
    body = _b64(json.dumps({"a": address, "h": host, "s": score, "d": day}, separators=(",", ":"), ensure_ascii=False).encode())
    return body + "." + _sign(body)


def read_token(token: str) -> dict | None:
    """The payload of a token with a right signature, or None. Nothing else is trusted."""
    try:
        body, mac = token.split(".")
        if not body or not hmac.compare_digest(_sign(body), mac):
            return None
        d = json.loads(_unb64(body))
        a, h, sc, dy = d["a"], d["h"], d["s"], d["d"]
        if not (isinstance(a, str) and isinstance(h, str) and type(sc) is int and isinstance(dy, str)):
            return None
        if not (0 <= sc <= 100 and h and len(h) <= 60 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", dy) and re.match(r"https?://", a)):
            return None
        return {"token": token, "address": a, "host": h, "score": sc, "day": dy}
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


# ================================================================== the card
def _font(size: int):
    return ImageFont.load_default(size)


def _mark(height: int) -> Image.Image:
    """The Lean Design mark, drawn from the polylines of web/logo.svg (white arc, orange arc, the ring), supersampled."""
    svg = (config.STUDIO_DIR / "web" / "logo.svg").read_text()
    vx, vy, vw, vh = 68.6, 42.3, 447.8, 378.8
    k = 4 * height / vh
    W, H = int(vw * k) + 1, int(vh * k) + 1

    def pt(x, y):
        return ((x - vx) * k, (y - vy) * k)

    def shape(d, cut_x, cut_r):
        nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", d)]
        pts = [pt(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        keep = Image.new("L", (W, H), 0)
        kd = ImageDraw.Draw(keep)
        kd.rectangle([0, 0, pt(cut_x, 0)[0], H], fill=255)
        cx, cy = pt(454.4, 311.4)
        kd.ellipse([cx - cut_r * k, cy - cut_r * k, cx + cut_r * k, cy + cut_r * k], fill=0)
        return ImageChops.multiply(m, keep)

    paths = re.findall(r'<path d="([^"]+)"', svg)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.paste(Image.new("RGBA", (W, H), (255, 255, 255, 255)), (0, 0), shape(paths[0], 446.4, 116.0))
    img.paste(Image.new("RGBA", (W, H), ORANGE + (255,)), (0, 0), shape(paths[1], 432.4, 130.0))
    d = ImageDraw.Draw(img)
    cx, cy = pt(454.4, 311.4)
    for r, col in ((60.0, (255, 255, 255, 255)), (46.0, ORANGE + (255,))):
        d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], fill=col)
    return img.resize((int(W / 4), int(H / 4)), Image.LANCZOS)


def make_card(top_of_page: Image.Image | None, host: str, score: int) -> Image.Image:
    """top_of_page: the site's picture at any scale (its top 1440 by 900 is used), or None: the card then has no picture."""
    card = Image.new("RGB", CARD, GROUND)
    d = ImageDraw.Draw(card)
    pw = 640
    if top_of_page is not None:
        src = top_of_page.convert("RGB")
        w, h = src.size
        top = src.crop((0, 0, w, min(h, round(w * 900 / 1440))))  # the first 1440 by 900 of the page, in the stored scale
        top = top.resize((pw, max(1, round(pw * top.height / top.width))), Image.LANCZOS)
    else:
        top = None
    ph = top.height if top else round(pw * 900 / 1440)
    x0, y0 = 48, (CARD[1] - ph) // 2
    d.rounded_rectangle([x0 - 8, y0 - 8, x0 + pw + 8, y0 + ph + 8], radius=14, fill=RAISE)
    if top is not None:
        mask = Image.new("L", top.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, top.width - 1, top.height - 1], radius=8, fill=255)
        card.paste(top, (x0, y0), mask)
    else:
        mk = _mark(120)
        card.paste(mk, (x0 + (pw - mk.width) // 2, y0 + ph // 2 - mk.height // 2), mk)
    rx = 736
    mark = _mark(52)
    card.paste(mark, (rx, 56), mark)
    d.text((rx + mark.width + 14, 56 + 26), "Lean Design", font=_font(34), fill=TEXT, anchor="lm")
    d.text((rx - 4, 330), str(score), font=_font(230), fill=ORANGE, anchor="ls")
    d.text((rx, 392), "of 100", font=_font(48), fill=SOFT, anchor="ls")
    size = 40
    while size > 20 and d.textlength(host, font=_font(size)) > CARD[0] - rx - 48:
        size -= 2
    label = host
    while len(label) > 4 and d.textlength(label, font=_font(size)) > CARD[0] - rx - 48:
        label = label[:-2]
    d.text((rx, 560), label + ("…" if label != host else ""), font=_font(size), fill=TEXT, anchor="ls")
    return card


# ================================================================== the share
def _cache_file(token: str) -> Path:
    return _dir() / (hashlib.sha256(token.encode()).hexdigest()[:32] + ".png")


def _save_card(token: str, img: Image.Image) -> bytes:
    import io
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    f = _cache_file(token)
    tmp = f.with_name(f.name + f".{os.getpid()}.{_rnd.token_hex(3)}.tmp")
    tmp.write_bytes(buf.getvalue())
    os.replace(tmp, f)
    return buf.getvalue()


def make(aid: str, origin: str) -> dict:
    """The link of a reading: the same reading gives the same link. Only the card cache is written."""
    a = store.get(aid)
    if not a:
        raise StudioError(f"There is no assessment '{aid}'.", 404)
    address, host = a.get("address") or "", host_of(a.get("address"))
    if not host or a.get("score") is None or not re.match(r"https?://", address):
        raise StudioError(NOT_SITE, 400)
    if len(address) > 1000:
        raise StudioError("The address of the site is too long to share.", 400)
    day = str(a.get("at") or "")[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        day = date.today().isoformat()
    score = max(0, min(100, int(round(a["score"]))))
    token = make_token(address, host, score, day)
    if not _cache_file(token).is_file():
        pic = store.picture_path(aid)
        if pic:
            with Image.open(pic) as im:
                _save_card(token, make_card(im, host, score))
    return answer({"token": token, "host": host, "score": score}, origin)


def answer(m: dict, origin: str) -> dict:
    link = f"{origin}/s/{m['token']}"
    return {"slug": m["token"], "link": link, "post": post_text(m["host"], m["score"]), "card": link + "/card.png"}


def _first_screen(address: str) -> Image.Image | None:
    """The site's first screen again, through the guarded and pinned fetch of a site reading (shots.take); None when it cannot be had in time."""
    import io
    box: dict = {}
    cancel = threading.Event()

    def run():
        try:
            png = shots.take(address, cancel=cancel)
            im = Image.open(io.BytesIO(bytes(png)))
            im.load()
            box["im"] = im
        except Exception as e:  # a site that does not answer, a refused address, a broken page: no picture, never an error page
            box["err"] = type(e).__name__
    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(REDRAW_SECONDS)
    if t.is_alive():
        cancel.set()
        return None
    return box.get("im")


def card_bytes(token: str) -> bytes | None:
    """The card of a share: from the cache, else drawn again (at most REDRAWS at once; a second request for the same token waits for the first)."""
    m = read_token(token)
    if not m:
        return None
    f = _cache_file(token)
    with _locks_guard:
        lock = _locks.setdefault(token, threading.Lock())
    with lock:
        try:
            return f.read_bytes()
        except OSError:
            pass
        got = _redraw_slots.acquire(timeout=REDRAW_SECONDS)
        try:
            im = _first_screen(m["address"]) if got else None
        finally:
            if got:
                _redraw_slots.release()
        card = make_card(im, m["host"], m["score"])
        if im is None:
            import io
            buf = io.BytesIO()
            card.save(buf, "PNG")
            return buf.getvalue()  # not cached: the site may answer next time
        return _save_card(token, card)


# ================================================================== the public page
def page(m: dict, origin: str) -> str:
    e = html.escape
    link = f"{origin}/s/{m['token']}"
    title = f"{m['host']} scores {m['score']} of 100 on Lean Design"
    desc = "Lean Design reads the picture of a site against proved design rules and gives it a score of 100. Score your site."
    tags = "".join(f'<meta {k}="{p}" content="{e(v, quote=True)}">\n' for k, p, v in [
        ("property", "og:type", "website"), ("property", "og:title", title), ("property", "og:description", desc),
        ("property", "og:image", link + "/card.png"), ("property", "og:image:width", "1200"), ("property", "og:image:height", "630"), ("property", "og:url", link),
        ("name", "twitter:card", "summary_large_image"), ("name", "twitter:title", title), ("name", "twitter:description", desc), ("name", "twitter:image", link + "/card.png")])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{tags}<meta name="robots" content="noindex"><link rel="icon" href="/logo.svg" type="image/svg+xml">
<style>
@font-face {{ font-family: "Instrument Sans"; src: url("/fonts/instrument-sans-latin-wght-normal.woff2") format("woff2"); font-weight: 400 700; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 24px; background: hsl(225 20% 3%); color: hsl(225 18% 96%); font: 400 16px/1.4 "Instrument Sans", system-ui, sans-serif; }}
main {{ width: min(720px, 100%); display: grid; gap: 20px; }}
img {{ width: 100%; height: auto; border-radius: 14px; background: hsl(225 13% 8.5%); display: block; }}
.row {{ display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }}
.score {{ font-size: 64px; font-weight: 600; line-height: 1; color: hsl(16 100% 62%); font-variant-numeric: tabular-nums; }}
.of {{ color: hsl(225 11% 72%); font-size: 20px; }}
h1 {{ font-size: 20px; font-weight: 600; margin: 0; overflow-wrap: anywhere; }}
.day {{ color: hsl(225 8% 58%); font-size: 14px; margin-left: auto; }}
a.go {{ justify-self: start; height: 40px; padding: 0 20px; display: inline-flex; align-items: center; border-radius: 99px; background: hsl(225 18% 96%); color: hsl(225 20% 8%); font-weight: 600; text-decoration: none; }}
a.go:focus-visible {{ outline: 2px solid hsl(16 100% 62%); outline-offset: 3px; }}
</style></head><body><main>
<img src="/s/{m['token']}/card.png" width="1200" height="630" alt="The score card of {e(m['host'])}: {m['score']} of 100">
<div class="row"><span class="score">{m['score']}</span><span class="of">of 100</span><h1>{e(m['host'])}</h1><span class="day">{e(m['day'])}</span></div>
<a class="go" href="/">Score your site</a>
</main></body></html>"""


def mount(app) -> None:
    """The routes are class-based Starlette routes (one path, the methods as handlers), added to the app's router."""
    import asyncio

    from fastapi.responses import HTMLResponse
    from starlette.endpoints import HTTPEndpoint
    from starlette.requests import Request
    from starlette.routing import Route

    from . import accounts

    def origin(request: Request) -> str:
        return accounts._origin(request)

    def plain_404():
        return HTMLResponse("<!doctype html><meta charset=utf-8><title>Not found</title><body style=\"font:16px system-ui;padding:40px\">This share does not exist.</body>", status_code=404, headers={"Cache-Control": "no-store"})

    class Share(HTTPEndpoint):
        """GET: can this reading be shared. POST: the link of the share (the same link each time)."""

        async def get(self, request: Request):
            from fastapi.responses import JSONResponse
            aid = request.path_params["aid"]
            a = store.get(aid)
            if not a:
                raise StudioError(f"There is no assessment '{aid}'.", 404)
            return JSONResponse({"can": bool(host_of(a.get("address")))})

        async def post(self, request: Request):
            from fastapi.responses import JSONResponse
            return JSONResponse(await asyncio.to_thread(make, request.path_params["aid"], origin(request)))

    class Page(HTTPEndpoint):
        async def get(self, request: Request):
            m = read_token(request.path_params["slug"])
            if not m:
                return plain_404()
            return HTMLResponse(page(m, origin(request)), headers={"Cache-Control": "no-cache"})

    class Card(HTTPEndpoint):
        async def get(self, request: Request):
            from fastapi.responses import Response
            png = await asyncio.to_thread(card_bytes, request.path_params["slug"])
            if png is None:
                return plain_404()
            return Response(png, media_type="image/png", headers={"Cache-Control": "public, max-age=300"})

    app.router.routes.extend([Route("/api/assessments/{aid}/share", Share), Route("/s/{slug}", Page), Route("/s/{slug}/card.png", Card)])
