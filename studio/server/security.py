"""Who may call. Pure ASGI, wraps everything including /mcp.

No LEAN_TOKEN (your own machine): the Host must be a loopback name and an Origin, if the browser sends one, must be this
server's own address. That stops a web page on another site from calling the local API, including DNS rebinding.
LEAN_TOKEN set (deployed): every /api and /mcp call except /api/health needs `Authorization: Bearer <token>`.
"""
from __future__ import annotations

import hmac
import json
import time
from urllib.parse import urlsplit

from . import calllog, config, ctx, keys

LOOPBACK = {"127.0.0.1", "localhost", "::1", "[::1]"}
BODY_LIMIT = config.MAX_BYTES * 4 // 3 + 64 * 1024  # base64 of a 25 MB picture, plus the wrapper


def session_value(token: str) -> str:
    """What the cookie holds: a keyed hash of the token, never the token itself."""
    return hmac.new(token.encode(), b"lean-design-session", "sha256").hexdigest()


class BodyTooLarge(Exception):
    pass


def _host_only(host: str) -> str:
    host = host.strip().lower()
    if host.startswith("["):
        return host.split("]")[0] + "]"
    return host.rsplit(":", 1)[0] if host.count(":") == 1 else host


async def _send_json(send, status: int, message: str, extra=()):
    body = json.dumps({"error": message}).encode()
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()), *extra]})
    await send({"type": "http.response.body", "body": body})


def _open_under_any_name(scope, path: str) -> bool:
    """Public mode only (STUDIO_PUBLIC=1). A hosting platform probes the app under its own internal Host name, and the page
    and the health answer hold nothing private: a GET of those answers under any name. Every other call keeps the list."""
    from . import public
    if not public.enabled() or scope["method"] not in ("GET", "HEAD"):
        return False
    return path == "/api/health" or not (path.startswith("/api") or path.startswith("/mcp"))


KEYED = {"/api/assess", "/api/layout/read"}
_QUIET = {"health", "calls_log", "get_settings", "session_get", "session_open", "session_close", "scenes_index", "openapi", "swagger_ui_html", "swagger_ui_redirect"}


class SecurityMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        path = scope.get("path", "")
        protected = path.startswith("/api") or path.startswith("/mcp")
        token = config.token()
        if token is None:
            host = headers.get("host", "")
            if _host_only(host) not in LOOPBACK | config.extra_hosts() and not _open_under_any_name(scope, path):
                return await _send_json(send, 403, "This studio answers only on 127.0.0.1 or localhost. The Host name of this call is not allowed.")
            origin = headers.get("origin")
            if origin is not None:
                if urlsplit(origin).netloc.lower() != host.strip().lower():
                    return await _send_json(send, 403, "A page from another site may not call the studio. This call was refused.")
        elif protected and path != "/api/health" and not (path == "/api/session" and scope["method"] == "POST"):
            auth = headers.get("authorization", "")
            given = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
            ok = bool(given) and hmac.compare_digest(given.encode(), token.encode())
            if not ok:
                cookies = {}
                for part in headers.get("cookie", "").split(";"):
                    if "=" in part:
                        k, v = part.split("=", 1)
                        cookies[k.strip()] = v.strip()
                c = cookies.get("lean_session", "")
                if c and hmac.compare_digest(c.encode(), session_value(token).encode()):
                    ok = True
                    origin = headers.get("origin")  # a cookie is sent by the browser on its own: a call that changes things must come from this page
                    if scope["method"] not in ("GET", "HEAD", "OPTIONS") and origin is not None and urlsplit(origin).netloc.lower() != headers.get("host", "").strip().lower():
                        return await _send_json(send, 403, "A page from another site may not call the studio. This call was refused.")
            if not ok:
                return await _send_json(send, 401, "This studio needs its token. Send the header 'Authorization: Bearer <token>'.",
                                        [(b"www-authenticate", b'Bearer realm="lean-design"')])
        cl = headers.get("content-length")
        if cl and cl.isdigit() and int(cl) > BODY_LIMIT:
            return await _send_json(send, 413, "The upload is larger than 25 MB. Save the picture smaller, for example as a JPEG of 2000 pixels wide.")
        seen = 0
        started = False

        async def counted_receive():
            nonlocal seen
            msg = await receive()
            if msg["type"] == "http.request":
                seen += len(msg.get("body", b""))
                if seen > BODY_LIMIT:
                    raise BodyTooLarge()
            return msg

        async def tracked_send(msg):
            nonlocal started
            if msg["type"] == "http.response.start":
                started = True
            await send(msg)

        key_tok = None
        if path in KEYED:  # the key of this person's call reaches the thread of the reading through this variable
            try:
                key_tok = ctx.person_key_var().set(keys.resolve(headers))
            except Exception:
                key_tok = None
        log_it = path.startswith("/api") and "sec-fetch-site" not in headers  # the screens' own calls are not logged
        t0 = time.time()
        tok = calllog.holder.set({}) if log_it else None
        try:
            await self.app(scope, counted_receive, tracked_send)
        except BodyTooLarge:
            if not started:
                await _send_json(send, 413, "The upload is larger than 25 MB. Save the picture smaller, for example as a JPEG of 2000 pixels wide.")
        finally:
            if log_it:
                route = scope.get("route")
                name = getattr(route, "name", "") or ""
                if name and name not in _QUIET:
                    pp = scope.get("path_params") or {}
                    what = calllog.holder.get().get("what") or next(iter(pp.values()), "")
                    calllog.record("api", name, what, (time.time() - t0) * 1000)
                calllog.holder.reset(tok)
            if key_tok is not None:
                ctx.person_key_var().reset(key_tok)
