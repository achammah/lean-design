"""Which addresses the server may open: the guard for a site that a stranger types.

check(address) -> (ok, reason). Only http and https, no user or password, ports 80 and 443, a host that is no name of this
machine, and every address that the host resolves to is a public one. The same check runs for each redirect and each
request of the page (server/shots.py). The resolver is a parameter: resolver(host, port) -> list of address texts.
"""
from __future__ import annotations

import concurrent.futures
import ipaddress
import re
import socket
from urllib.parse import urlsplit, urlunsplit

NOT_PUBLIC = "This is not a public web address."
NOT_FOUND = "No site was found at this address."
EMPTY = "Type the address of a site."
PORTS = (None, 80, 443)
_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://")
_OPAQUE = re.compile(r"^(javascript|data|mailto|file|about|blob|view-source|tel|ftp):", re.I)
_RESOLVE = None  # tests put a fake resolver here; None means the system one
_pool = concurrent.futures.ThreadPoolExecutor(max_workers=8, thread_name_prefix="netguard")


def system_resolver(host: str, port: int) -> list[str]:
    return [i[4][0] for i in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]


def normalize(address) -> str | None:
    """The full address that check() judges: a scheme is added when none is typed. None when there is nothing to judge."""
    a = str(address or "").strip()
    if not a:
        return None
    if not _SCHEME.match(a):
        if _OPAQUE.match(a):
            return a
        a = "https://" + a.lstrip("/")
    try:
        p = urlsplit(a)
    except ValueError:
        return a
    if p.scheme in ("http", "https") and p.netloc and not p.path:
        return urlunsplit((p.scheme, p.netloc, "/", p.query, p.fragment))
    return a


def _bad(ip) -> bool:
    if ip.version == 6:
        if ip.ipv4_mapped is not None:
            return _bad(ip.ipv4_mapped)
        if ip in ipaddress.ip_network("64:ff9b::/96"):
            return _bad(ipaddress.ip_address(int(ip) & 0xFFFFFFFF))
        if ip.is_site_local:
            return True
    return bool(ip.is_loopback or ip.is_private or ip.is_link_local or ip.is_multicast or ip.is_unspecified or ip.is_reserved or not ip.is_global)


def _literal(host: str):
    """An IP given as a literal, also in the odd forms that a system resolver accepts (2130706433, 0x7f.1). None for a name."""
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        pass
    if re.fullmatch(r"[0-9a-fA-FxX.]+", host):
        try:
            return ipaddress.ip_address(socket.inet_aton(host))
        except OSError:
            return None
    return None


def check(address, resolver=None) -> tuple[bool, str]:
    url = normalize(address)
    if url is None:
        return False, EMPTY
    if len(url) > 2048 or re.search(r"[\s\x00-\x1f\x7f]", url):
        return False, NOT_PUBLIC
    try:
        p = urlsplit(url)
        port = p.port
        host = p.hostname
    except ValueError:
        return False, NOT_PUBLIC
    if p.scheme not in ("http", "https") or not host or p.username is not None or p.password is not None or port not in PORTS or "%" in host:
        return False, NOT_PUBLIC
    host = host.rstrip(".").lower()
    if not host or host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        return False, NOT_PUBLIC
    lit = _literal(host)
    if lit is not None:
        return (False, NOT_PUBLIC) if _bad(lit) else (True, "")
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        return False, NOT_PUBLIC
    resolve = resolver or _RESOLVE or system_resolver
    try:
        found = _pool.submit(resolve, host, port or (80 if p.scheme == "http" else 443)).result(timeout=5)
    except Exception:
        return False, NOT_FOUND
    if not found:
        return False, NOT_FOUND
    for text in found:
        try:
            ip = ipaddress.ip_address(str(text).split("%")[0])
        except ValueError:
            return False, NOT_PUBLIC
        if _bad(ip):
            return False, NOT_PUBLIC
    return True, ""


def pin_host(host: str, port: int, resolver=None) -> str:
    """Resolve `host` ONCE and return the address to connect to. Every address that the name gives must be public, else ValueError(NOT_PUBLIC).
    The caller connects to the returned address and keeps the name for the Host header and the certificate, so a name that answers
    differently the second time changes nothing."""
    host = (host or "").rstrip(".").lower()
    if not host or host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        raise ValueError(NOT_PUBLIC)
    lit = _literal(host)
    if lit is not None:
        if _bad(lit):
            raise ValueError(NOT_PUBLIC)
        return str(lit)
    resolve = resolver or _RESOLVE or system_resolver
    try:
        found = _pool.submit(resolve, host.encode("idna").decode("ascii"), port).result(timeout=5)
    except Exception:
        raise ValueError(NOT_FOUND) from None
    ips = []
    for text in found or []:
        try:
            ip = ipaddress.ip_address(str(text).split("%")[0])
        except ValueError:
            raise ValueError(NOT_PUBLIC) from None
        if _bad(ip):
            raise ValueError(NOT_PUBLIC)
        ips.append(ip)
    if not ips:
        raise ValueError(NOT_FOUND)
    ips.sort(key=lambda i: i.version)  # IPv4 first
    return str(ips[0])
