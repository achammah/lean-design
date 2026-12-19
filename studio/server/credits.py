"""Credits: a signed-in person buys credits through Stripe at cost and spends them on readings.

Money is kept in millionths of a US dollar ("micro"), as whole numbers. An account's credits are documents of kind "credits",
one per event, key `buy-<checkout session id>` or `use-<reading id>`, value {"micro": +N or -N, "day", "what", "at"}.
The balance is the sum of the events: no balance document that could be written twice.

Routes: GET /api/credits, POST /api/credits/checkout {pack}, POST /api/credits/confirm {session}.
What pays for a reading of a signed-in person (public mode): their own model key (nothing charged), else the 10 free readings,
else credits: admitted when the balance is at least MIN_BALANCE; afterwards its real model cost (the record's "cost") is one `use-` event.

Settings (read at call time): STRIPE_SECRET_KEY, else STRIPE_KEY_FILE, else stripe-test.key in the folder of the key files (LEAN_KEYS_DIR, default ~/.lean-design), STRIPE_FEE_PERCENT (2.9),
STRIPE_FEE_FIXED_USD (0.30), STRIPE_API_BASE (default https://api.stripe.com; a stand-in in tests). The key is never printed, logged or returned.
"""
import asyncio
import contextvars
import datetime
import json
import logging
import os
import re
import secrets as _rnd
import urllib.error
import urllib.parse
import urllib.request
from decimal import ROUND_CEILING, Decimal

from . import accountdb, accounts, public

log = logging.getLogger("studio.credits")

KIND = "credits"
PACKS = (5, 10, 20)          # US dollars of credits
MIN_BALANCE = 50_000         # 0.05 USD: about two readings
NEEDS_CREDITS = "Add credits or your own model key to read more screens."
NOT_SET_UP = "Payments are not set up on this studio yet."
NO_FEE = "The studio adds nothing: credits pay the model at its own price."
NOT_OPENED = "The payment page could not be opened. Try again."
NOT_CONFIRMED = "That payment could not be confirmed. Nothing was added."
NOT_PAID = "That payment is not complete yet. Nothing was added."
MAX_CAPTURE = 8 * 1024 * 1024


# ---------------------------------------------------------------- the price
def _setting(name: str, default: str) -> Decimal:
    try:
        return Decimal(os.environ.get(name, "").strip() or default)
    except Exception:
        return Decimal(default)


def price(pack: int) -> dict:
    """The itemised price of one pack, to the cent: after Stripe's fee the studio receives exactly the credits."""
    pct, fixed = _setting("STRIPE_FEE_PERCENT", "2.9"), _setting("STRIPE_FEE_FIXED_USD", "0.30")
    credits = Decimal(pack)
    total = ((credits + fixed) / (1 - pct / 100) * 100).to_integral_value(rounding=ROUND_CEILING) / 100
    fee = total - credits
    return {"pack": pack, "credits_usd": f"{credits:.2f}", "fee_usd": f"{fee:.2f}", "total_usd": f"{total:.2f}",
            "micro": pack * 1_000_000, "total_cents": int(total * 100)}


def packs() -> list:
    return [price(p) for p in PACKS]


# ---------------------------------------------------------------- the key and Stripe
def stripe_key() -> str:
    k = os.environ.get("STRIPE_SECRET_KEY", "").strip()
    if k:
        return k
    from keysdir import keys_dir
    path = os.environ.get("STRIPE_KEY_FILE", "").strip() or str(keys_dir() / "stripe-test.key")
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def _stripe(method, path, key, form=None):
    """One call to Stripe. Returns (status, json or {}). Never logs the key, the body or the answer's text."""
    base = os.environ.get("STRIPE_API_BASE", "").rstrip("/") or "https://api.stripe.com"
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {key}", "Accept": "application/json",
                                          **({"Content-Type": "application/x-www-form-urlencoded"} if data is not None else {})})
    try:
        r = urllib.request.urlopen(req, timeout=20)
    except urllib.error.HTTPError as e:
        r = e
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        log.warning("credits: Stripe could not be reached (%s)", type(e).__name__)
        return 0, {}
    try:
        text = r.read().decode("utf-8", "replace")
    finally:
        r.close()
    try:
        j = json.loads(text)
    except ValueError:
        j = {}
    return (r.status if hasattr(r, "status") else r.code), (j if isinstance(j, dict) else {})


# ---------------------------------------------------------------- the account's events
def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def events(request) -> list:
    rows = accountdb.list(request, KIND)
    out = []
    for r in rows:
        v = r.get("value") or {}
        if isinstance(v.get("micro"), int):
            out.append({"key": r["key"], "micro": v["micro"], "day": v.get("day", ""), "what": v.get("what", ""), "at": v.get("at", "")})
    out.sort(key=lambda e: e["at"], reverse=True)
    return out


def balance_of(request) -> int:
    return sum(e["micro"] for e in events(request))


def _event(micro: int, what: str) -> dict:
    now = _now()
    return {"micro": micro, "day": now[:10], "what": what, "at": now}


def usd(micro: int) -> str:
    return f"{micro / 1_000_000:.4f}"


# ---------------------------------------------------------------- the routes
def _status(request) -> dict:
    ev = events(request)
    on = bool(stripe_key())
    return {"balance": sum(e["micro"] for e in ev), "balance_usd": usd(sum(e["micro"] for e in ev)), "payments": on,
            "notice": "" if on else NOT_SET_UP, "events": ev[:20], "packs": packs(), "no_fee": NO_FEE, "minimum": MIN_BALANCE}


def checkout(request, pack):
    account = accounts.need(request)
    if pack not in PACKS or isinstance(pack, bool):
        raise accounts.AccountError("Choose a pack of 5, 10 or 20 dollars.", 400)
    key = stripe_key()
    if not key:
        raise accounts.AccountError(NOT_SET_UP, 503)
    p, origin = price(pack), accounts._origin(request)
    form = {"mode": "payment", "client_reference_id": account["id"], "metadata[account]": account["id"], "metadata[pack]": str(pack),
            "line_items[0][quantity]": "1", "line_items[0][price_data][currency]": "usd",
            "line_items[0][price_data][unit_amount]": str(p["total_cents"]),
            "line_items[0][price_data][product_data][name]": f"Studio credits, {p['credits_usd']} USD (fee {p['fee_usd']})",
            "success_url": origin + "/#/credits?paid={CHECKOUT_SESSION_ID}", "cancel_url": origin + "/#/credits"}
    status, j = _stripe("POST", "/v1/checkout/sessions", key, form)
    if status != 200 or not isinstance(j.get("url"), str):
        log.warning("credits: Stripe refused to open a session (status %s)", status)
        raise accounts.AccountError(NOT_OPENED, 502)
    return {"url": j["url"]}


def confirm(request, session) -> dict:
    account = accounts.need(request)
    if not isinstance(session, str) or not re.fullmatch(r"cs_[A-Za-z0-9_]{4,200}", session):
        raise accounts.AccountError(NOT_CONFIRMED, 400)
    key = stripe_key()
    if not key:
        raise accounts.AccountError(NOT_SET_UP, 503)
    status, j = _stripe("GET", "/v1/checkout/sessions/" + urllib.parse.quote(session, safe=""), key)
    if status != 200:
        log.warning("credits: Stripe did not give the session (status %s)", status)
        raise accounts.AccountError(NOT_CONFIRMED, 400 if status in (400, 404) else 502)
    if j.get("payment_status") != "paid":
        raise accounts.AccountError(NOT_PAID, 402)
    meta = j.get("metadata") if isinstance(j.get("metadata"), dict) else {}
    try:
        pack = int(meta.get("pack", ""))
    except ValueError:
        pack = 0
    if (meta.get("account") != account["id"] or pack not in PACKS or j.get("amount_total") != price(pack)["total_cents"]
            or str(j.get("currency", "")).lower() != "usd"):
        log.warning("credits: a paid session did not match its account or its pack")
        raise accounts.AccountError(NOT_CONFIRMED, 400)
    first = accountdb.create(request, KIND, "buy-" + session, _event(pack * 1_000_000, f"Bought {pack} USD of credits"))
    return {**_status(request), "added": first}


def mount(app) -> None:
    from fastapi import Request

    async def body_of(request: Request) -> dict:
        try:
            b = await request.json()
        except Exception:
            b = {}
        return b if isinstance(b, dict) else {}

    @app.get("/api/credits")
    async def credits_get(request: Request):
        accounts.need(request)
        return await asyncio.to_thread(_status, request)

    @app.post("/api/credits/checkout")
    async def credits_checkout(request: Request):
        accounts.need(request)
        return await asyncio.to_thread(checkout, request, (await body_of(request)).get("pack"))

    @app.post("/api/credits/confirm")
    async def credits_confirm(request: Request):
        accounts.need(request)
        return await asyncio.to_thread(confirm, request, (await body_of(request)).get("session"))


# ---------------------------------------------------------------- spending: the admission and the charge of a reading
_CTX: contextvars.ContextVar = contextvars.ContextVar("CREDITS_CTX", default=None)
_installed = False


def install():
    """Idempotent. Lets the signed-in person's credits admit a reading after the free ones (public.py is not changed: its
    admit_reading is wrapped here), and lets the two POST routes through the read-only door of public mode (the routes themselves need a person)."""
    global _installed
    if _installed:
        return
    _installed = True
    orig = public.admit_reading

    def admit_reading(pid, ip, own_key, now=None):
        try:
            return orig(pid, ip, own_key, now)
        except public.Refused as r:
            c = _CTX.get()
            if c is None or r.status != 402 or r.need != "key":
                raise
            if c["balance"] < MIN_BALANCE:
                raise public.Refused(402, NEEDS_CREDITS, need="credits") from None
            token = orig(pid, ip, True, now)  # the minute limit still counts; no free reading is used
            token["credits"] = True
            c["admitted"] = True
            return token

    public.admit_reading = admit_reading
    rx = re.compile(r"^/api/credits/(checkout|confirm)$")
    if not any(m == "POST" and r.pattern == rx.pattern for m, r in public.ALLOWED_WRITES):
        public.ALLOWED_WRITES.append(("POST", rx))


def _record_of(body: bytes, ndjson: bool):
    """The record of a finished reading: the JSON answer, or the {"done": record} line of a stream. None when it failed."""
    try:
        if ndjson:
            lines = [ln for ln in body.decode("utf-8", "replace").splitlines() if ln.strip()]
            last = json.loads(lines[-1]) if lines else {}
            return last.get("done") if isinstance(last, dict) else None
        j = json.loads(body)
        return j if isinstance(j, dict) else None
    except ValueError:
        return None


def charge(request, record) -> int:
    """Write the one `use-` event of a finished reading: its real model cost from the record. Returns the micro charged (0 when none)."""
    if not isinstance(record, dict) or not isinstance(record.get("cost"), (int, float)) or isinstance(record.get("cost"), bool):
        return 0
    micro = int(round(record["cost"] * 1_000_000))
    if micro <= 0:
        return 0
    rid = str(record.get("id") or _rnd.token_hex(8))
    accountdb.create(request, KIND, "use-" + rid, _event(-micro, "Reading " + rid))
    return micro


class CreditsMiddleware:
    """Pure ASGI, outside PublicMiddleware and inside AccountMiddleware. For a reading of a signed-in person it fetches the balance
    first (so admit_reading, which cannot wait, knows it), and when the reading was admitted on credits it writes the charge after it ends."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST" or scope.get("path") not in public.READING_PATHS or not public.enabled():
            return await self.app(scope, receive, send)
        from starlette.requests import Request
        request = Request(scope)
        if accounts.current(request) is None:
            return await self.app(scope, receive, send)
        try:
            balance = await asyncio.to_thread(balance_of, request)
        except Exception as e:  # no balance known: the reading is refused as if there were no credits
            log.warning("credits: the balance could not be read (%s)", type(e).__name__)
            balance = 0
        ctx = {"balance": balance, "admitted": False}
        tok = _CTX.set(ctx)
        seen = {"status": 0, "ndjson": False, "chunks": [], "size": 0}

        async def tracked(msg):
            if msg["type"] == "http.response.start":
                seen["status"] = msg["status"]
                ct = dict(msg.get("headers", [])).get(b"content-type", b"").decode("latin-1")
                seen["ndjson"] = "ndjson" in ct
            elif msg["type"] == "http.response.body" and ctx["admitted"] and seen["size"] <= MAX_CAPTURE:
                seen["chunks"].append(msg.get("body", b""))
                seen["size"] += len(msg.get("body", b""))
            await send(msg)

        try:
            await self.app(scope, receive, tracked)
        finally:
            _CTX.reset(tok)
        if ctx["admitted"] and seen["status"] < 400 and seen["size"] <= MAX_CAPTURE:
            try:
                await asyncio.to_thread(charge, request, _record_of(b"".join(seen["chunks"]), seen["ndjson"]))
            except Exception as e:  # the reading was given; a charge that failed is logged, never retried silently
                log.error("credits: the charge of a reading could not be written (%s)", type(e).__name__)
