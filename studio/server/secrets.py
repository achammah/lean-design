"""A key or token never reaches an answer or a log. Every text that leaves the server goes through redact()."""
from __future__ import annotations

import logging
import os
import re

_PATTERNS = [re.compile(p) for p in (r"AIza[0-9A-Za-z_\-]{20,}", r"sk-[A-Za-z0-9_\-]{20,}", r"(?i)bearer\s+[A-Za-z0-9._~+/=\-]{8,}",
                                       r"(?i)(key|token|secret|password)=[^&\s\"']+", r"nxs_[A-Za-z0-9_\-]{8,}")]
_PATTERNS.append(re.compile(r"(?i)x-gemini-key[\"']?\s*[:=]\s*[A-Za-z0-9_\-]{20,}"))


def _scrub_names() -> tuple:
    """Names of environment variables whose value is scrubbed: the fixed ones, PLATFORM_API_KEY, and the comma list in LEAN_SCRUB_NAMES."""
    extra = tuple(n.strip() for n in os.environ.get("LEAN_SCRUB_NAMES", "").split(",") if n.strip())
    return ("GEMINI_API_KEY", "LEAN_TOKEN", "PLATFORM_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY") + extra


def _known() -> list[str]:
    vals = [os.environ.get(n, "").strip() for n in _scrub_names()]
    try:  # the key of the person whose call this is, and every key a person saved
        from . import ctx, keys
        vals.append(ctx.person_key_var().get() or "")
        vals.extend(keys.all_saved())
    except Exception:
        pass
    from keysdir import keys_dir
    f = keys_dir() / "gemini.key"
    try:
        if f.is_file():
            vals.append(f.read_text().strip())
    except OSError:
        pass
    return [v for v in vals if len(v) >= 8]


def redact(text) -> str:
    s = str(text)
    for v in _known():
        s = s.replace(v, "[key removed]")
    for p in _PATTERNS:
        s = p.sub("[key removed]", s)
    return s


class RedactFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            if record.name == "uvicorn.access":  # its formatter reads the args: keep their shape
                if isinstance(record.args, tuple):
                    record.args = tuple(redact(a) if isinstance(a, str) else a for a in record.args)
            else:
                record.msg = redact(record.getMessage())
                record.args = ()
        except Exception:
            pass
        return True


def install_log_filter() -> None:
    for name in ("", "uvicorn", "uvicorn.error", "uvicorn.access", "mcp", "server"):
        lg = logging.getLogger(name)
        if not any(isinstance(f, RedactFilter) for f in lg.filters):
            lg.addFilter(RedactFilter())
        for h in lg.handlers:
            if not any(isinstance(f, RedactFilter) for f in h.filters):
                h.addFilter(RedactFilter())
