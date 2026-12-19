"""The picture of the whole page of a site, taken in a headless WebKit with a fresh profile.

take(address) -> PNG bytes (a Shot: bytes with .cut and .page_height). Width 1440, the page from its top to its end: loaded, scrolled
once to its end in steps so that late parts load, back to the top, then one picture. A page taller than MAX_HEIGHT is cut there.
No stored sign-in, no downloads. Every request of the page, at every moment, goes through the same guard as the typed address
(server/netguard.py): the main address, each redirect (at most 3) and each sub-request. A refused sub-request is blocked and the
page still loads; a refused main address or redirect stops the picture with a plain sentence. Only the picture is kept.

The browser work of one picture runs in a child process of its own (server/shots_child.py), in its own process group, with a deadline: take() stops
the whole group at the stated limit (see MARGIN below) or when `cancel` is set, whatever the page or the browser library does. The parent trusts
nothing of the page: the worker speaks only lines `@@shots {json}` (a step, an error sentence with its status, or the result) and the PNG in a file,
which is read as bytes and checked for its signature. A call that stands in a guard or a resolve (only tests do) runs in this process as before.

Limits, one per step (the answer of the site is `budget`, 20 s): LOAD_WAIT after the page's first paint, SCROLL_BUDGET for the walk
down, SHOT_BUDGET for the picture. A page that never stops loading still ends with a picture of what is there.
"""
from __future__ import annotations

import json
import logging
import os
import platform
import pwd
import queue
import re
import resource
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import httpx

from . import netguard
from .secrets import redact

WIDTH, HEIGHT, BUDGET, MAX_REDIRECTS = 1440, 900, 20.0, 3
MAX_HEIGHT = 8 * 900  # 7,200 px: 8 screens, the most the setting STUDIO_SITE_MAX_HEIGHT can give
LOAD_WAIT, SCROLL_BUDGET, SHOT_BUDGET, LAUNCH = 6.0, 10.0, 10.0, 5.0
# Waits of the page's load: each depends on the sub-requests the page makes; "quiet" is no sub-request in flight.
FETCH_PARALLEL = 8  # sub-requests of one page fetched at once; depends on the two places of _slots (at most 16 connections of the server in all)
LOAD_QUIET, LOAD_QUIET_MAX = 0.5, 8.0  # after the load event (or LOAD_WAIT): quiet for 0.5 s, for at most 8 s
SCROLL_QUIET_MAX = 1.5  # after each scroll step: quiet, at least SCROLL_PAUSE and at most this
TILE_FLOOR, TILE_QUIET_MAX, TILE_ANIM_MAX = 0.35, 1.0, 1.2  # before each part of the picture: at least 0.35 s, quiet for at most 1 s, finite animations for at most 1.2 s
MAX_RESTARTS = 2  # the walk starts again from the top this many times when the main frame goes elsewhere or reloads
BLANK_MIN_WINDOWS, BLANK_LIMIT, RETRY_FACTOR = 3, 0.6, 2  # a page this many windows high with this share in flat runs: one more walk with every wait doubled
EXTRA_PASS = 40.0  # seconds that restarts and the second walk may add together: they begin only while RESTART_MIN seconds are left of work_total()
RESTART_MIN = 12.0
BLANK_END_SHARE = 0.25  # a picture of BLANK_MIN_WINDOWS or more whose last window is one flat colour and whose blank share is this or more did not finish loading
BLANK_TOLERANCE = 6  # levels per channel within which pixels of a row, and a row and the row before it, count as one flat colour
LIGHT_PARALLEL, LIGHT_WINDOW = 4, 600  # the lighter try: at most this many sub-requests at once, and parts of this window height (the width stays WIDTH)
BLANK = "The page did not finish loading. Try again in a moment."
# The stated limit of one picture, counted from the start of its worker: BUDGET (or the budget given) + LAUNCH + LOAD_WAIT + SCROLL_BUDGET + SHOT_BUDGET x 1.5
# (the picture is built of one shot per screen, and may take that long) + MARGIN for the start of the worker, the joining of the tiles and the file of the result.
# Past it the worker and its whole process group are stopped: TERM, then KILL after STOP_GRACE seconds. It depends on the five numbers above, and on nothing else.
SECOND_TRY_CLOCK = 90.0  # the second try (another engine, or the lighter way) has a clock of its own, whatever the first try used; at least this, if the first ended on its clock
MARGIN, STOP_GRACE, POLL = 15.0, 2.0, 0.1  # MARGIN also covers one part of the picture that runs past the first clock (a screenshot waits SHOT_BUDGET)
GROUP_GONE_WAIT = 3.0  # after the KILL: how long take waits for the whole process group to be gone before it frees the place


def work_total() -> float:
    """The seconds the browser may work after the site has answered: the wait for the load, the quiet after it, the walk, the pictures (1.5 x SHOT_BUDGET), and
    EXTRA_PASS for restarts and the second walk together. Read at each picture."""
    return LOAD_WAIT + LOAD_QUIET_MAX + SCROLL_BUDGET + SHOT_BUDGET * 1.5 + EXTRA_PASS


def stated_limit(budget: float) -> float:
    """The ONE upper limit of a picture, from the start of its worker: the answer of the site (`budget`) + LAUNCH + work_total() (the first try) +
    SECOND_TRY_CLOCK (the second try, when the first crashed) + MARGIN. With the defaults 20 + 5 + 79 + 90 + 15 = 209 seconds."""
    return budget + LAUNCH + work_total() + SECOND_TRY_CLOCK + MARGIN
RESULT_MARK = "@@shots "  # a line of the worker that starts with this is a message of the protocol; every other line is ignored
SCROLL_STEP, SCROLL_PAUSE, SCROLL_MAX_STEPS = 700, 0.25, 40
STEPS = ("Finding the site", "Loading the page", "Scrolling to its end", "Taking the picture", "Trying another way")  # the fifth only when the first try failed
TIMEOUT = "The site did not answer in 20 seconds."
AROUND = "The site sends you around too many times."


def max_height() -> int:
    """The height at which a page is cut: STUDIO_SITE_MAX_HEIGHT in pixels, default 7200, between 900 (one screen) and 7200. Read at each picture."""
    try:
        v = int(os.environ.get("STUDIO_SITE_MAX_HEIGHT", "").strip())
    except ValueError:
        return MAX_HEIGHT
    return MAX_HEIGHT if v <= 0 else max(HEIGHT, min(v, MAX_HEIGHT))


def cut_note() -> str:
    """The sentence of the record of a cut page, with the true number of screens that were kept."""
    n = round(max_height() / HEIGHT, 1)
    return f"The page is cut after {n:g} screens."


CUT_NOTE = cut_note()  # the sentence for the default height
_slots = threading.BoundedSemaphore(2)  # two sites open at once; the rest wait for their turn within the budget


class Shot(bytes):
    """The picture, with what is known about the page."""
    cut = False
    page_height = 0
    blank_share = 0.0
    lighter = False
    engine = "webkit"


class ShotError(Exception):
    """`message` is the sentence for the visitor; `detail` is the real error of the browser library behind it (type and the first 300
    characters), for the log only: it is never shown to the visitor."""

    def __init__(self, message: str, status: int = 502, detail: str = ""):
        super().__init__(message)
        self.message, self.status, self.detail = message, status, detail


def _detail(e: BaseException) -> str:
    """The real error behind a visitor's sentence: its type and the first 300 characters of its text."""
    return clean_log_text(f"{type(e).__name__}: {' '.join(str(e).split())}")[:300]  # cleaned before it is cut: a path of the host or a value of the environment never reaches a line


SWITCHES = ("nogl", "nomedia", "small", "nojs", "one", "slow", "chromium", "inview")  # operator only, for one reading (see take)


def parse_switches(text) -> frozenset:
    """The names of a comma list that are switches; the rest is dropped."""
    return frozenset(x for x in (p.strip().lower() for p in str(text or "").split(",")) if x in SWITCHES)


def _guard_default(url: str):
    return netguard.check(url)


_log = logging.getLogger("studio.shots")
_ROOT = Path(__file__).resolve().parents[len((__package__ or "server").split("."))]  # the folder that holds the top package: where the worker starts


def _child_command(url: str, budget: float, out: Path, switches: frozenset = frozenset()) -> list[str]:
    """The command of the worker of one picture: the same Python, the module shots_child, the address, the budget and the file for the PNG
    (and the switches of an operator, when there are some)."""
    cmd = [sys.executable, "-m", f"{__package__ or 'server'}.shots_child", url, repr(float(budget)), str(out)]
    return cmd + [",".join(sorted(switches))] if switches else cmd


def _ps_rows() -> list[tuple[int, int, int, int, str]]:
    """(pid, ppid, pgid, rss in KB, program name) of every process, read with ps; empty when it cannot be read."""
    try:
        out = subprocess.run(["ps", "-axo", "pid=,ppid=,pgid=,rss=,comm="], capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    rows = []
    for line in out.splitlines():
        parts = line.split(None, 4)
        try:
            rows.append((int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3]), os.path.basename(parts[4]) if len(parts) > 4 else "?"))
        except (ValueError, IndexError):
            continue
    return rows


CGROUP_ROOT = "/sys/fs/cgroup"  # where the readers look for the container's files (a test points it at a folder of stand-in files)


def _never(default):
    """A reader of a fact gives its stand-in on ANY exception: a fact can never hurt a reading."""
    import functools

    def deco(fn):
        @functools.wraps(fn)
        def inner(*a, **k):
            try:
                return fn(*a, **k)
            except Exception:  # noqa: BLE001
                return default() if callable(default) else default
        return inner
    return deco


def _safe(fn, default="?"):
    try:
        return fn()
    except Exception:  # noqa: BLE001
        return default


@_never((-1, []))
def tree_info(root_pid: int, pgid: int | None = None, n: int = 3) -> tuple[int, list[tuple[str, int]]]:
    """The resident memory in MB of a process and all it started (and every process of the group `pgid` when given), and the `n` biggest of them as (name, MB).
    (-1, []) when ps cannot be read."""
    rows = _ps_rows()
    if not rows:
        return -1, []
    mine = {root_pid}
    grew = True
    while grew:
        grew = False
        for pid, ppid, g, rss, name in rows:
            if pid not in mine and (ppid in mine or (pgid is not None and g == pgid)):
                mine.add(pid)
                grew = True
    mem = [(name, rss // 1024, pid) for pid, _, _, rss, name in rows if pid in mine]
    top = sorted(mem, key=lambda t: -t[1])[:n]
    return sum(m for _, m, _ in mem), [(name, mb) for name, mb, _ in top]


def _tree_rss_mb(root_pid: int, pgid: int | None = None) -> int:
    return tree_info(root_pid, pgid)[0]


def _read_bytes(path: str) -> int | None:
    try:
        text = Path(path).read_text().strip()
        n = int(text) if text.isascii() and text.isdigit() else None
        return n
    except Exception:  # noqa: BLE001  a file with odd content (not UTF-8, not a number) gives no number
        return None


@_never((-1, -1))
def container_memory(root: str | None = None) -> tuple[int, int]:
    """(in use, limit) of the container in MiB, -1 for what cannot be read or has no limit: the cgroup v2 files memory.current and memory.max, else the v1 files."""
    root = root or CGROUP_ROOT
    cur, lim = _read_bytes(f"{root}/memory.current"), _read_bytes(f"{root}/memory.max")  # "max" is no number: no limit
    if cur is None:
        cur, lim = _read_bytes(f"{root}/memory/memory.usage_in_bytes"), _read_bytes(f"{root}/memory/memory.limit_in_bytes")
        if lim is not None and lim >= 1 << 60:  # v1 says "no limit" with a huge number
            lim = None
    if cur is None:
        return -1, -1
    return cur // (1 << 20), (lim // (1 << 20) if lim is not None else -1)


def _read_text(path: str) -> str | None:
    try:
        return Path(path).read_text().strip()
    except Exception:  # noqa: BLE001  a missing file, or one that is no UTF-8 text
        return None


def _num(text: str | None) -> int:
    """A whole number (0 or more, ASCII digits) from a file; "max" and everything else that is no number is -1."""
    try:
        return int(text) if text is not None and text.isascii() and text.isdigit() else -1
    except Exception:  # noqa: BLE001
        return -1


@_never(lambda: {"oom": -1, "oom_kill": -1, "mem_peak_mb": -1, "pids_max": -1, "pids_current": -1, "pids_peak": -1})
def cgroup_facts(root: str | None = None) -> dict:
    """What the container's control group says about itself, -1 where a file is missing or says "max": the memory.events counters oom and oom_kill, the
    highest memory use, and the process counts. cgroup v2 files, else the v1 files."""
    root = root or CGROUP_ROOT
    oom = oom_kill = -1
    ev = _read_text(f"{root}/memory.events")
    if ev is not None:
        d = dict(line.split(None, 1) for line in ev.splitlines() if len(line.split(None, 1)) == 2)
        oom, oom_kill = _num(d.get("oom")), _num(d.get("oom_kill"))
    else:
        v1 = _read_text(f"{root}/memory/memory.oom_control")
        if v1 is not None:
            d = dict(line.split(None, 1) for line in v1.splitlines() if len(line.split(None, 1)) == 2)
            oom_kill = _num(d.get("oom_kill"))
    peak = _num(_read_text(f"{root}/memory.peak"))
    if peak < 0:
        peak = _num(_read_text(f"{root}/memory/memory.max_usage_in_bytes"))
    pm, pc, pp = (_num(_read_text(f"{root}/pids.{k}")) for k in ("max", "current", "peak"))
    if pc < 0:
        pm, pc = _num(_read_text(f"{root}/pids/pids.max")), _num(_read_text(f"{root}/pids/pids.current"))
    return {"oom": oom, "oom_kill": oom_kill, "mem_peak_mb": peak // (1 << 20) if peak >= 0 else -1, "pids_max": pm, "pids_current": pc, "pids_peak": pp}


@_never((-1, -1))
def shm_facts(path: str = "/dev/shm") -> tuple[int, int]:
    """(use, size) in MiB of the shared-memory folder, (-1, -1) when it cannot be read."""
    try:
        st = os.statvfs(path)
    except OSError:
        return -1, -1
    size = st.f_blocks * st.f_frsize // (1 << 20)
    return size - st.f_bavail * st.f_frsize // (1 << 20), size


@_never((-1, -1))
def limit_facts() -> tuple[int, int]:
    """The soft limits of this process on open files and on processes (-1 for no limit or unreadable)."""
    out = []
    for name in ("RLIMIT_NOFILE", "RLIMIT_NPROC"):
        try:
            v = resource.getrlimit(getattr(resource, name))[0]
            out.append(-1 if v == resource.RLIM_INFINITY else v)
        except (AttributeError, ValueError, OSError):
            out.append(-1)
    return out[0], out[1]


def host_text() -> str:
    """The new facts of a line of the log: the shared memory, the oom counters, the highest memory use, the process counts, the limits of this process.
    A fact that cannot be read is "?"; the line is always written."""
    c, (su, ss), (nf, npr) = _safe(cgroup_facts, {}), _safe(shm_facts, ("?", "?")), _safe(limit_facts, ("?", "?"))
    g = lambda k: c.get(k, "?")  # noqa: E731
    return (f"shm={su}/{ss}MiB oom={g('oom')} oom_kill={g('oom_kill')} mem_peak={g('mem_peak_mb')}MiB pids={g('pids_current')}/{g('pids_max')}(peak {g('pids_peak')}) "
            f"nofile={nf} nproc={npr}")


@_never(-1)
def own_rss_mb(pid: int | None = None) -> int:
    """The resident memory in MB of a process (this one by default), -1 when it cannot be read."""
    pid = pid or os.getpid()
    try:
        pages = int(Path(f"/proc/{pid}/statm").read_text().split()[1])
        return pages * os.sysconf("SC_PAGE_SIZE") // (1 << 20)
    except (OSError, ValueError, IndexError):
        pass
    try:
        out = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True, timeout=3).stdout.strip()
        return int(out) // 1024
    except (OSError, ValueError, subprocess.SubprocessError):
        return -1


def memory_facts(root_pid: int | None = None, server_pid: int | None = None, top: list | None = None) -> str:
    """One piece of a log line: the memory in use and the limit of the container, the resident memory of the server process, and the three biggest
    processes of the tree of `root_pid` (the worker; this process by default) with their resident memory. `top` is a reading made earlier.
    Never raises: a fact that cannot be read is "?"."""
    used, limit = _safe(container_memory, ("?", "?"))
    if top is None:
        top = _safe(lambda: tree_info(root_pid or os.getpid())[1], [])
    tops = _safe(lambda: ", ".join(f"{n}:{mb}MiB" for n, mb in top), "?")
    return f"container={used}/{limit}MiB server_rss={_safe(lambda: own_rss_mb(server_pid))}MiB top=[{tops}] {_safe(host_text)}"


def log_memory(what: str, *args) -> None:
    """A line of the log with the memory facts of the server: used at the start of the server and after each reading."""
    try:
        text = what % args if args else what
    except Exception:  # noqa: BLE001
        text = str(what)
    _log.info("%s: %s", text, _safe(lambda: memory_facts(top=[])))


def _stop_group(proc: subprocess.Popen) -> None:
    """TERM to the whole process group of the worker, KILL after STOP_GRACE seconds, then the worker is reaped. Never raises."""
    for sig, wait in ((signal.SIGTERM, STOP_GRACE), (signal.SIGKILL, 5.0)):
        try:
            os.killpg(proc.pid, sig)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            proc.wait(timeout=wait)
            break
        except subprocess.TimeoutExpired:
            continue
    # a member of the group may outlive the worker itself (or its KILL may land late on a loaded machine): KILL again and wait until the group is empty
    end = time.monotonic() + GROUP_GONE_WAIT
    while True:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
            os.killpg(proc.pid, 0)
        except ProcessLookupError:
            return  # no member is left
        except PermissionError:
            return  # only stopped members that no one has collected yet are left (the system does it)
        if time.monotonic() >= end:
            _log.warning("picture worker group %s still has a member after %.0f s", proc.pid, GROUP_GONE_WAIT)
            return
        time.sleep(0.05)


def clean_log_text(text: str) -> str:
    """The ONE cleaning of every line of the log that carries text of the worker's error file (what the browser library and the browser say): every value of the
    environment of 4 characters or more is replaced by <env>, also in its URL-encoded forms, longest first; then the redaction of secrets. Never raises."""
    try:
        from urllib.parse import quote, quote_plus
        forms = set()
        for v in os.environ.values():
            if len(v) >= 4:
                forms.update({v, quote(v, safe=""), quote_plus(v), quote(v)})
        for f in sorted((f for f in forms if len(f) >= 4), key=len, reverse=True):
            text = text.replace(f, "<env>")
        return redact(text)
    except Exception:  # noqa: BLE001  a fact of the log never hurts a reading; what cannot be cleaned is not shown
        return "(text withheld: it could not be cleaned)"


ERR_TAIL_BYTES = 64 * 1024  # of the worker's error file (the browser library's debug lines among them) at most the last 64 KB are ever read, whatever its size


def _tail_bytes(path: Path, n: int = ERR_TAIL_BYTES) -> bytes:
    """The last `n` bytes of a file, read without reading the rest."""
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - n))
        return f.read(n)


def _tail_text(path: Path, n: int = ERR_TAIL_BYTES) -> str:
    """The last `n` bytes of a file as text. When they do not start at the start of the file, the first line is partial (a value of the environment may be cut
    in it, and no cleaning could then know it): it is dropped."""
    size = path.stat().st_size
    text = _tail_bytes(path, n).decode("utf-8", "replace")
    if size > n:
        k = text.find("\n")
        text = text[k + 1:] if k >= 0 else ""
    return text


def _last_chars(text: str, n: int = 400) -> str:
    """The last `n` characters of an already cleaned text, from a line boundary when there is one inside them."""
    if len(text) <= n:
        return text
    cut = text[-n:]
    if text[-n - 1] != "\n" and "\n" in cut:
        cut = cut.split("\n", 1)[1]
    return cut


BROWSER_LINE = re.compile(r"pw:browser \[pid=\d+\](?:\[(?:err|out)\] | <process did exit:)")


def _browser_words(err_path: Path) -> str:
    """The last 40 lines (300 characters each) of what the browser PROCESS said (its own error and output lines) and the line that tells how it ended (exit code,
    signal), from the error file of the worker. Every other line (the library's launch line and the rest) is dropped; the text is cleaned before it is cut."""
    try:
        lines = [l for l in _tail_text(err_path).splitlines() if BROWSER_LINE.search(l)][-40:]
    except Exception:  # noqa: BLE001
        return "(nothing)"
    return " | ".join(clean_log_text(l)[:300] for l in lines) or "(nothing)"


def engines_installed(factory=None) -> dict:
    """For each engine of the browser library, whether its executable EXISTS on disk, as the library itself answers (it starts its driver for it).
    {"webkit": True, "chromium": False}; None for an engine whose answer could not be had."""
    out = {"webkit": None, "chromium": None}
    try:
        if factory is None:
            from playwright.sync_api import sync_playwright as factory
        with factory() as pw:
            for name in out:
                try:
                    out[name] = Path(getattr(pw, name).executable_path).exists()
                except Exception:  # noqa: BLE001
                    out[name] = None
    except Exception:  # noqa: BLE001
        pass
    return out


def host_report() -> dict:
    """What the host looks like, for the operator: the facts of the lines of the log read now, the processor limit, the memory of the machine, the kernel
    and the versions of the browser library and its browser. No value of the environment and no path of a key file."""
    used, limit = container_memory()
    su, ss = shm_facts()
    nf, npr = limit_facts()

    def cpu_text():
        cpu = _read_text(f"{CGROUP_ROOT}/cpu.max")
        if cpu is None:
            q, per = _num(_read_text(f"{CGROUP_ROOT}/cpu/cpu.cfs_quota_us")), _num(_read_text(f"{CGROUP_ROOT}/cpu/cpu.cfs_period_us"))
            cpu = f"{q} {per}" if q >= 0 else "?"
        return cpu

    def meminfo_values():
        out = {}
        for line in (_read_text("/proc/meminfo") or "").splitlines():
            k, _, v = line.partition(":")
            out[k] = _num(v.split()[0]) // 1024 if v.split() and v.split()[0].isdigit() else -1
        return out

    cpu, meminfo = _safe(cpu_text, "?"), _safe(meminfo_values, {})
    try:
        from importlib.metadata import version
        pw_version = version("playwright")
    except Exception:  # noqa: BLE001
        pw_version = "?"
    browsers: dict = {}
    try:
        import playwright
        spec = json.loads((Path(playwright.__file__).parent / "driver" / "package" / "browsers.json").read_text())
        browsers = {b["name"]: {"revision": b.get("revision"), "version": b.get("browserVersion")} for b in spec.get("browsers", []) if b.get("name") in ("webkit", "chromium")}
    except Exception:  # noqa: BLE001
        pass
    return {"container": {"used_mb": used, "limit_mb": limit}, "cgroup": cgroup_facts(), "shm": {"used_mb": su, "size_mb": ss}, "limits": {"nofile": nf, "nproc": npr},
            "cpu_max": cpu, "mem_total_mb": meminfo.get("MemTotal", -1), "mem_available_mb": meminfo.get("MemAvailable", -1), "kernel": _safe(platform.release),
            "playwright": pw_version, "browser": browsers, "engines_installed": _safe(engines_installed, {})}


def _run_child(cmd: list[str], limit: float, on_step, cancel, out: Path, cwd=None) -> Shot:
    """Run the worker `cmd` in a process group of its own and wait for it with one deadline (`limit` seconds from now).
    Steps it reports go to on_step; `cancel` stops it at once (ShotError "Cancelled.", 499); past the deadline it is stopped (ShotError TIMEOUT, 504).
    The result is read only from its protocol lines and from the file `out`. The group is stopped in every case before this returns."""
    err_path = Path(str(out) + ".err")
    with open(err_path, "wb") as err:
        # the browser library's debug channel is on in the worker only: what the browser says on its error output lands in the worker's error file
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, start_new_session=True, cwd=cwd or _ROOT, env={**os.environ, "DEBUG": "pw:browser"})
        lines: queue.Queue = queue.Queue()

        def read():
            for raw in proc.stdout:
                lines.put(raw)
            lines.put(None)

        threading.Thread(target=read, daemon=True).start()
        started = time.monotonic()
        deadline = started + limit
        result, last_step, stats, last_part, peak, next_sample, last_top = None, 2, None, 0, 0, 0.0, []
        shm_peak = pids_peak = -1
        try:
            while result is None:
                if cancel is not None and cancel.is_set():
                    raise ShotError("Cancelled.", 499)
                if time.monotonic() >= deadline:
                    raise ShotError(TIMEOUT, 504)
                if time.monotonic() >= next_sample:  # the memory of the worker and what it started, once a second
                    try:  # a fact can never hurt a reading: whatever the sample finds, the picture goes on
                        total, last_top = tree_info(proc.pid, proc.pid)
                        peak = max(peak, total)
                        shm_peak, pids_peak = max(shm_peak, shm_facts()[0]), max(pids_peak, cgroup_facts()["pids_current"])
                    except Exception as e:  # noqa: BLE001
                        _log.warning("sample of the memory failed: %s", type(e).__name__)
                    next_sample = time.monotonic() + 1.0
                try:
                    raw = lines.get(timeout=POLL)
                except queue.Empty:
                    continue
                if raw is None:
                    break
                text = raw.decode("utf-8", "replace").rstrip("\n")
                if not text.startswith(RESULT_MARK):
                    continue
                try:
                    msg = json.loads(text[len(RESULT_MARK):])
                except ValueError:
                    continue
                if not isinstance(msg, dict):
                    continue
                if isinstance(msg.get("stats"), dict):
                    stats = msg["stats"]
                elif isinstance(msg.get("log"), str):
                    _log.log(logging.WARNING if msg.get("level") == "warning" else logging.INFO, "%s", msg["log"][:900])
                    if "page process crashed" in msg["log"]:
                        time.sleep(0.2)  # the browser's last words may still be on their way to the file
                        _log.warning("browser said: %s", _browser_words(err_path))
                elif isinstance(msg.get("part"), int) and not isinstance(msg["part"], bool):
                    last_part = msg["part"]
                elif isinstance(msg.get("step"), int) and not isinstance(msg["step"], bool):
                    last_step = msg["step"]
                    if on_step:
                        on_step(msg["step"])
                elif "error" in msg or msg.get("ok"):
                    result = msg
        finally:
            _stop_group(proc)
            proc.stdout.close()
    if result is None or "error" in result:
        if result is not None and isinstance(result.get("error"), str) and isinstance(result.get("status"), int):
            detail = str(result.get("detail", ""))[:340]
            _log.warning("picture failed: status=%s sentence=%r step=%s part=%s after=%.1fs peak_mb=%s shm_peak_mb=%s pids_peak=%s %s real error: %s", result["status"], result["error"][:300], last_step,
                         last_part, time.monotonic() - started, peak, shm_peak, pids_peak, memory_facts(top=last_top), detail or "(none)")
            raise ShotError(result["error"][:300], result["status"], detail)
        try:  # clean first, then cut: a value of the environment split by the cut would not be known any more
            tail = _last_chars(clean_log_text(_tail_text(err_path)))
        except Exception:  # noqa: BLE001
            tail = "(the error file could not be read)"
        _log.warning("picture worker ended without a result (code %s): %s", proc.returncode, tail)
        raise ShotError("The site could not be opened.", 502, f"worker ended with code {proc.returncode}: {tail[-200:]}")
    try:
        png = out.read_bytes()
        cut, height = result.get("cut") is True, int(result["page_height"])
    except (OSError, KeyError, TypeError, ValueError):
        raise ShotError("The site could not be opened.", 502) from None
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ShotError("The site could not be opened.", 502)
    shot = Shot(png)
    shot.cut, shot.page_height = cut, height
    _log.info("picture done: %.1fs in all, %s, shm_peak_mb=%s pids_peak=%s %s", time.monotonic() - started, stats or "no stats", shm_peak, pids_peak, memory_facts(top=last_top))
    return shot


def take(address: str, guard=None, budget: float = BUDGET, on_step=None, cancel=None, resolve=None, switches=None) -> Shot:
    """`guard(url) -> (ok, reason)` is a parameter so that a test can stand in a local page; the default is netguard.check.
    `resolve(host, port) -> address` is the pin: it runs once per host and the page is connected to that address (default netguard.pin_host).
    on_step(n) is called with 1..4 as the steps begin; cancel is a threading.Event that stops the work (at once: the worker is stopped).
    With no guard and no resolve (the two callers) the picture is taken in a child process and ends at the stated limit at the latest.
    `switches` (a set of names of SWITCHES; the route gives them only to the operator) change how this one picture is taken: nogl, nomedia, small, nojs, one, slow."""
    sw = frozenset(switches or ())
    first = guard or _guard_default

    def step(n):
        if cancel is not None and cancel.is_set():
            raise ShotError("Cancelled.", 499)
        if on_step:
            on_step(n)

    step(1)
    url = netguard.normalize(address)
    ok, why = first(url) if url else (False, netguard.EMPTY)
    if not ok:
        raise ShotError(why, 422)
    step(2)
    if not _slots.acquire(timeout=max(0.1, budget)):
        raise ShotError("Too many sites are being opened. Try again in a moment.", 503)
    try:
        if guard is not None or resolve is not None:
            return _work(url, guard, resolve, budget, step, cancel, switches=sw)
        limit = stated_limit(budget)
        with tempfile.TemporaryDirectory(prefix="shot-") as tmp:
            out = Path(tmp) / "shot.png"
            return _run_child(_child_command(url, budget, out, sw) if sw else _child_command(url, budget, out), limit, on_step, cancel, out)
    finally:
        _slots.release()


HIDE_FIXED = "() => document.querySelectorAll('*').forEach((e) => { const c = getComputedStyle(e), r = e.getBoundingClientRect(); if (c.position === 'fixed' || (c.position === 'sticky' && r.top <= 1 && r.height < 150)) { e.setAttribute('data-shots-hidden', '1'); e.style.setProperty('visibility', 'hidden', 'important'); } })"
SHOW_FIXED = "() => document.querySelectorAll('[data-shots-hidden]').forEach((e) => { e.style.removeProperty('visibility'); e.removeAttribute('data-shots-hidden'); })"  # the page back as it was before the bars were hidden


NO_3D = """(() => {
  const none = new Set(['webgl', 'webgl2', 'experimental-webgl', 'webgpu']);
  for (const C of [window.HTMLCanvasElement, window.OffscreenCanvas]) {
    if (!C || !C.prototype.getContext) continue;
    const g = C.prototype.getContext;
    C.prototype.getContext = function (type, ...rest) { return none.has(String(type)) ? null : g.call(this, type, ...rest); };
  }
  try { Object.defineProperty(navigator, 'gpu', { value: undefined, configurable: true }); } catch (e) {}
})();"""
FILM_EXT = re.compile(r"\.(mp4|m4v|webm|mov|ogv|ogg|mp3|m4a|wav|aac|flac|opus|m3u8|mpd)$", re.I)
HEAVY = "The page is too heavy for the site's browser."


def _crashed(e: BaseException) -> bool:
    """The page process of the browser died ("Target crashed", "Page crashed") or the browser went away ("Target page, context or browser has been closed",
    TargetClosedError; nothing of ours closes it before the end): the real error of the library says so, in the error itself or in its detail."""
    text = (e.detail if isinstance(e, ShotError) else f"{type(e).__name__}: {e}").lower()
    return "crashed" in text or "has been closed" in text or "targetclosed" in text


async def _attempt(run, lighter: bool):
    """One try of the picture; a test replaces this function to stand in a crash of the page process."""
    return await run(lighter)


class NotInstalled(ShotError):
    """The engine asked for is not installed on this host (the library says its program does not exist)."""


class _Renav(Exception):
    """The main frame went to another address, or reloaded, while the page was being walked."""


def _work(url: str, guard, resolve, budget: float, step, cancel, report=None, note=None, switches=frozenset()) -> Shot:
    """The browser work of one picture, for an address that is already normalised and has passed the first check. It runs in the child
    process of the picture (server/shots_child.py), or in this process when a test stands in a guard. `guard` and `resolve` are the
    stand-ins of a test; with none, every request of the page goes through netguard's check and pin. on_step(n) is called with 3 and 4.
    report(dict) gets, once the picture is built, the seconds of each part, the number of sub-requests, how many were in flight when the
    picture began, the restarts of the walk and the blank share. The work is one asynchronous run: the sub-requests of the page are
    fetched up to FETCH_PARALLEL at a time (the library's async interface and an async HTTP client), each still judged and pinned."""
    import asyncio
    return asyncio.run(_work_async(url, guard, resolve, budget, step, cancel, report, note, frozenset(switches or ())))


def blank_share(canvas, window: int = HEIGHT) -> float:
    """The share of the picture's height that lies in runs of one flat colour at least one window high. A row is flat when its pixels are within
    BLANK_TOLERANCE levels of each other in every channel; a run is rows one after another that are flat and within BLANK_TOLERANCE levels of the FIRST row of the run (not of the row before: a smooth gradient that drifts by one level a row is a page, not a blank)."""
    import numpy as np
    a = np.asarray(canvas.convert("RGB")).astype(np.int16)
    mx, mn = a.max(axis=1), a.min(axis=1)  # per row and channel
    flat = ((mx - mn) <= BLANK_TOLERANCE).all(axis=1)
    mid = (mx + mn) // 2
    total, i, n = 0, 0, a.shape[0]
    while i < n:
        if not flat[i]:
            i += 1
            continue
        j = i + 1
        while j < n and flat[j] and (abs(mid[j] - mid[i]) <= BLANK_TOLERANCE).all():
            j += 1
        if j - i >= window:
            total += j - i
        i = j
    return total / max(1, n)


def flat_end_px(canvas) -> int:
    """How many rows at the very end of the picture are one flat colour (rows flat within BLANK_TOLERANCE, and within it of the last row)."""
    import numpy as np
    a = np.asarray(canvas.convert("RGB")).astype(np.int16)
    mx, mn = a.max(axis=1), a.min(axis=1)
    flat = ((mx - mn) <= BLANK_TOLERANCE).all(axis=1)
    mid = (mx + mn) // 2
    n, j = a.shape[0], a.shape[0] - 1
    while j >= 0 and flat[j] and (abs(mid[j] - mid[n - 1]) <= BLANK_TOLERANCE).all():
        j -= 1
    return n - 1 - j


def blank_verdict(canvas, share: float | None = None) -> dict:
    """Is this picture one of a page that did not finish loading? {"refuse": bool, "share", "flat_end_px", "rule"}. Two rules, for a picture of BLANK_MIN_WINDOWS windows or more:
    the blank share is BLANK_LIMIT or more; or the last window is one flat colour (flat_end_px of HEIGHT or more) and the blank share is BLANK_END_SHARE or more."""
    share = blank_share(canvas) if share is None else share
    end = flat_end_px(canvas)
    out = {"refuse": False, "share": round(share, 3), "flat_end_px": end, "rule": None}
    if canvas.height >= BLANK_MIN_WINDOWS * HEIGHT:
        if share >= BLANK_LIMIT:
            out.update(refuse=True, rule=f"share {share:.2f} >= {BLANK_LIMIT}")
        elif end >= HEIGHT and share >= BLANK_END_SHARE:
            out.update(refuse=True, rule=f"flat end {end}px >= {HEIGHT}px and share {share:.2f} >= {BLANK_END_SHARE}")
    return out


async def _work_async(url, guard, resolve, budget, step, cancel, report, note=None, sw=frozenset()) -> Shot:
    import asyncio
    import io

    from PIL import Image
    from playwright.async_api import Error as PwError, TimeoutError as PwTimeout, async_playwright

    pin_default = netguard.pin_host if guard is None else (lambda host, port: host)  # a test that stands in a guard also stands in the pin
    guard = guard or _guard_default
    pin = resolve or pin_default
    state = {"refused": None, "next": None}
    t_start = time.monotonic()
    work_until = t_start + budget + work_total()  # restarts and the second walk begin only while this has RESTART_MIN seconds left; no wait goes past it
    marks: dict[str, float] = {}
    live = {"requests": 0, "inflight": 0, "last": t_start, "at_shot": 0}
    gate = asyncio.Semaphore(FETCH_PARALLEL)  # a new one for each try (the lighter try has fewer)
    prog = {"part": 0}
    srv = os.getppid() if note else os.getpid()  # the server process: the parent of the worker

    def say(level: str, text: str):
        """A line for the log: from the worker it goes through the protocol to the log of the server, in this process it goes there directly."""
        if note:
            note(level, text)
        else:
            _log.log(logging.WARNING if level == "warning" else logging.INFO, "%s", text)
    pin_tasks: dict[tuple[str, int], asyncio.Future] = {}
    seen: dict[str, asyncio.Future] = {}
    client = httpx.AsyncClient(follow_redirects=False, timeout=15.0, trust_env=False, limits=httpx.Limits(max_connections=FETCH_PARALLEL))
    DROP = {"host", "content-length", "accept-encoding", "connection", "cookie", "proxy-authorization"}
    NOT_BACK = {"content-encoding", "content-length", "transfer-encoding", "connection"}

    async def fetch(req, u):
        """The request goes out from here, not from the browser: to the address that was checked, with the name kept as Host and
        for the certificate. The name is resolved once per host in this picture, whatever it answers later."""
        sp = urlsplit(u)
        port = sp.port or (443 if sp.scheme == "https" else 80)
        key = ((sp.hostname or "").lower(), port)
        if key not in pin_tasks:
            pin_tasks[key] = asyncio.ensure_future(asyncio.to_thread(pin, key[0], port))
        ip = await pin_tasks[key]
        target = httpx.URL(u).copy_with(host=ip)
        headers = {k: v for k, v in req.headers.items() if k.lower() not in DROP}
        headers["Host"] = sp.netloc.rsplit("@", 1)[-1]
        ext = {"sni_hostname": key[0]} if sp.scheme == "https" else {}
        return await client.request(req.method if u == req.url else "GET", target, headers=headers, content=req.post_data_buffer if u == req.url else None, extensions=ext)

    async def judge(u: str):
        if u not in seen:
            seen[u] = asyncio.ensure_future(asyncio.to_thread(guard, u))
        return await seen[u]

    def moved(d: int, lv):
        lv["inflight"] += d
        lv["last"] = time.monotonic()

    async def on_route(route):
        """WebKit follows a redirect inside the network layer and shows the route only the first request, so each hop is
        fetched here without following it: the hop is judged, then a navigation is sent again to the new address and a
        sub-request is fetched on to its end (at most 3 hops)."""
        req = route.request
        u = req.url
        if u.startswith(("data:", "blob:", "about:")):
            return await route.continue_()
        nav = req.is_navigation_request() and req.frame.parent_frame is None
        lv = live  # the counters of this try: a request of a page that was closed counts down there, not in the next try
        lv["requests"] += 1
        moved(1, lv)
        try:
            async with gate:
                for hop in range(MAX_REDIRECTS + 2):
                    ok2, why2 = await judge(u)
                    if not ok2:
                        if nav:
                            state["refused"] = why2
                        return await route.abort()
                    if (mode["lighter"] or "nomedia" in sw) and (req.resource_type == "media" or FILM_EXT.search(urlsplit(u).path)):
                        if mode["lighter"]:
                            return await route.fulfill(status=200, headers={"content-type": "application/octet-stream"}, body=b"")  # judged above; never asked from the site
                        return await route.abort()  # the switch nomedia
                    try:
                        resp = await fetch(req, u)
                    except ValueError as pe:  # the pin refused: a name that is not public
                        if nav:
                            state["refused"] = str(pe)
                        return await route.abort()
                    where = resp.headers.get("location")
                    if not (300 <= resp.status_code < 400 and where):
                        return await route.fulfill(status=resp.status_code, headers={k: v for k, v in resp.headers.items() if k.lower() not in NOT_BACK}, body=resp.content)
                    u = urljoin(u, where)
                    if nav:
                        state["next"] = u  # the loop below sends the browser there, after the guard has judged it
                        return await route.abort()
                return await route.abort()  # a sub-request that goes round more than 3 times is dropped
        except Exception:
            try:
                await route.abort()
            except Exception:
                pass
        finally:
            moved(-1, lv)

    async def quiet(floor: float, ceiling: float, stable: float = 0.0):
        """Wait until no sub-request has been in flight for `stable` seconds, for at least `floor` and at most `ceiling` seconds (and never past work_until)."""
        t = time.monotonic()
        end = min(t + ceiling, max(t, work_until))
        while True:
            now = time.monotonic()
            if now >= end or (now - t >= floor and live["inflight"] == 0 and now - live["last"] >= stable):
                return
            await asyncio.sleep(0.03)

    mode = {"lighter": False}  # set at the start of each try
    crashes: list[str] = []
    shown: set[int] = set()

    def step_once(n):  # the steps of the visitor run forward once, whichever try gives them
        if n not in shown:
            shown.add(n)
            step(n)

    async def body(engine: str, lighter: bool):
        """One try with one engine: a fresh browser and page. `lighter` asks for the lighter way (see LIGHT_*)."""
        nonlocal live, gate
        mode["lighter"], mode["engine"] = lighter, engine
        gate = asyncio.Semaphore(LIGHT_PARALLEL if lighter else FETCH_PARALLEL)
        win = LIGHT_WINDOW if lighter else HEIGHT  # the window height of this try: the walk steps and the parts of the picture
        cw, part = WIDTH, win
        if "small" in sw:  # the switch small: a window of 1280 x 720 and parts of 400 px
            cw, win, part = 1280, min(win, 720), 400
        prog["part"] = 0
        live = {"requests": live["requests"], "inflight": 0, "last": time.monotonic(), "at_shot": 0}
        async with async_playwright() as pw:
            # WebKit paints nothing when HOME names a folder that is not there (a service started with a made-up HOME): give it the real one
            home = os.environ.get("HOME", "")
            env = None if home and os.path.isdir(home) else {**os.environ, "HOME": pwd.getpwuid(os.getuid()).pw_dir}
            try:
                browser = await getattr(pw, engine).launch(timeout=int(LAUNCH * 1000) + 5000, env=env)
            except PwError as e:
                if "doesn't exist" in str(e).lower() or "executable doesn" in str(e).lower():  # the engine is not installed on this host
                    say("warning", f"{engine.capitalize()} is not installed on this host: {_detail(e)}")
                    raise NotInstalled("The site could not be opened.", 502, _detail(e)) from None
                raise
            try:
                ctx = await browser.new_context(viewport={"width": cw, "height": win}, java_script_enabled="nojs" not in sw, accept_downloads=False, service_workers="block", locale="en-US", reduced_motion="reduce",
                                                device_scale_factor=1)
                if lighter or "nogl" in sw:  # no 3D drawing context for the page's own scripts, and (in on_route) no films and no sound
                    await ctx.add_init_script(NO_3D)
                await ctx.route("**/*", on_route)
                # A web socket would leave the browser's own network layer: none is opened. A routed socket that is never connected to its
                # server stays inside the browser. The handler must call nothing of the browser library: it runs inside the library's own
                # event loop, and a call from there never returns (the picture then turns for ever at full processor use).
                await ctx.route_web_socket("**/*", lambda ws: None)
                page = await ctx.new_page()
                nav = {"walking": False, "flag": False}
                page.on("load", lambda *_: nav.__setitem__("flag", True) if nav["walking"] else None)  # a full load of the main frame while the page is walked

                async def goto_follow(target):
                    hops, answer_by = 0, time.monotonic() + budget
                    while True:
                        state["next"] = None
                        try:
                            return await page.goto(target, wait_until="domcontentloaded", timeout=max(500, int((answer_by - time.monotonic()) * 1000)))
                        except PwTimeout as e:
                            raise ShotError(TIMEOUT, 504, _detail(e)) from None
                        except PwError as e:
                            if state["refused"]:
                                raise ShotError(state["refused"], 422) from None
                            if state["next"]:
                                hops += 1
                                if hops > MAX_REDIRECTS:
                                    raise ShotError(AROUND, 422) from None
                                target = state["next"]
                                continue
                            if "timeout" in str(e).lower():
                                raise ShotError(TIMEOUT, 504, _detail(e)) from None
                            raise ShotError("The site could not be opened.", 502, _detail(e)) from None

                resp = await goto_follow(url)
                if resp is not None and resp.status >= 400:
                    raise ShotError(f"The site answered with an error (status {resp.status}) and cannot be scored.", 502)
                try:
                    await page.wait_for_load_state("load", timeout=int(LOAD_WAIT * 1000))
                except PwTimeout:
                    pass  # a page that is still loading is shown as it stands
                await quiet(0.0, LOAD_QUIET_MAX, LOAD_QUIET)
                marks["load"] = time.monotonic()
                step_once(3)
                restarts, give_up, stepped = 0, False, False

                def cancelled():
                    if cancel is not None and cancel.is_set():
                        raise ShotError("Cancelled.", 499)

                async def ev(js, arg=None):
                    """page.evaluate; an error while the page is going elsewhere is a restart of the walk, not a failure."""
                    try:
                        return await (page.evaluate(js) if arg is None else page.evaluate(js, arg))
                    except PwError as e:
                        if state["refused"]:
                            raise ShotError(state["refused"], 422) from None
                        if not give_up and not _crashed(e):
                            end = time.monotonic() + 3.0
                            while time.monotonic() < end and not (nav["flag"] or state["next"]):
                                await asyncio.sleep(0.05)
                            if nav["flag"] or state["next"]:
                                raise _Renav() from None
                        raise e

                def check_nav():
                    if nav["flag"] and not give_up:
                        raise _Renav()

                async def settle(k: float):
                    """Running animations of finite length end (at most TILE_ANIM_MAX seconds)."""
                    try:
                        await page.evaluate("(ms) => Promise.race([Promise.all(document.getAnimations().filter((a) => { const t = a.effect && a.effect.getComputedTiming(); return t && isFinite(t.endTime); })"
                                            ".map((a) => a.finished.catch(() => 0))), new Promise((r) => setTimeout(r, ms))])", int(TILE_ANIM_MAX * k * 1000))
                    except PwError:
                        pass

                async def one_pass(k: float):
                    nonlocal stepped
                    nav["flag"], nav["walking"] = False, True
                    try:
                        # one walk to the end, in steps: the page may grow while it goes (lazy parts), so its height is read again at each step
                        walk_end = min(time.monotonic() + SCROLL_BUDGET * k, work_until)
                        y, n = 0, 0
                        while n < SCROLL_MAX_STEPS and time.monotonic() < walk_end:
                            check_nav()
                            h = await ev("Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0)")
                            if y >= min(h, max_height()) - win:
                                break
                            y += min(SCROLL_STEP, win)
                            await ev("(y) => window.scrollTo(0, y)", y)
                            await quiet(SCROLL_PAUSE * k, SCROLL_QUIET_MAX * k)
                            n += 1
                            cancelled()
                        await ev("window.scrollTo(0, 0)")
                        await quiet(0.25 * k, 1.5 * k)  # fonts and the last images settle
                        check_nav()
                        # scrollHeight is never below the window: for a page shorter than the window, the height of the page itself is read
                        h = int(await ev("""() => { const d = document.documentElement, b = document.body, sh = Math.max(d.scrollHeight, b ? b.scrollHeight : 0);
                            return sh > innerHeight ? sh : Math.ceil(Math.max(d.getBoundingClientRect().height, b ? b.getBoundingClientRect().height : 0)); }"""))
                        if not stepped:
                            stepped = True
                            marks["walk"] = time.monotonic()
                            live["at_shot"] = live["inflight"]
                            step_once(4)
                        limit = max_height()
                        cut = h > limit
                        height = max(1, min(h, limit))
                        # The picture is built from one window-sized shot per screen, scrolled to in turn: parts that appear only while they are in the
                        # window (scroll-driven sections) are there, which a single tall capture from the top does not give. Fixed bars and sticky top bars show once, at the top.
                        canvas = Image.new("RGB", (cw, height), (255, 255, 255))
                        # every part is waited for as long as the clock of the try lasts (a fixed wait would leave the rest of the picture the white of the
                        # canvas on a slow host); the switch inview of the operator is read and has no further effect)
                        tile_end = work_until
                        await ev(SHOW_FIXED)  # before the first part of ANY walk (the first, a retake) the fixed and sticky bars are visible again: they show once, in that part
                        y = 0
                        try:
                            while y < height:
                                await ev("(y) => window.scrollTo(0, y)", y)
                                try:  # the page has shown this part (its watchers of the view have run) before the wait for quiet; bounded: a page whose scripts are off never answers
                                    await asyncio.wait_for(ev("() => Promise.race([new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))), new Promise((r) => setTimeout(r, 400))])"), 2.0)
                                except asyncio.TimeoutError:
                                    pass
                                await quiet(TILE_FLOOR * k if y else 0.0, TILE_QUIET_MAX * k)  # the first part comes right after the wait at the top
                                await settle(k)
                                check_nav()
                                at = int(await ev("window.scrollY"))
                                if y > 0:  # what is fixed or sticky at this moment (a bar that became so after the first part too) shows once, at the top
                                    await ev(HIDE_FIXED)
                                prog["part"] += 1
                                if note:
                                    note("part", prog["part"])
                                if "slow" in sw:
                                    await asyncio.sleep(0.5)  # the switch slow
                                shot = await page.screenshot(type="png", full_page=False, timeout=int(SHOT_BUDGET * 1000))
                                piece = Image.open(io.BytesIO(shot)).convert("RGB")
                                if part < win:
                                    piece = piece.crop((0, 0, piece.size[0], part))
                                canvas.paste(piece, (0, at))
                                if y == 0:
                                    await ev(HIDE_FIXED)
                                if at + part >= height or at < y - 1:  # the end of the page, or the page cannot scroll further
                                    break
                                if time.monotonic() > tile_end:
                                    break
                                y = at + part
                                cancelled()
                        except PwTimeout as e:
                            raise ShotError(TIMEOUT, 504, _detail(e)) from None
                        except PwError as e:
                            if state["refused"]:
                                raise ShotError(state["refused"], 422) from None
                            raise ShotError("The site could not be read to its end.", 502, _detail(e)) from None
                        return canvas, h, cut, await asyncio.to_thread(blank_share, canvas)
                    finally:
                        nav["walking"] = False

                async def attempt(k: float):
                    """One walk and picture; a main frame that goes elsewhere or reloads starts it again from the top once the new page has loaded."""
                    nonlocal restarts, give_up
                    while True:
                        try:
                            return await one_pass(k)
                        except _Renav:
                            if restarts >= MAX_RESTARTS or work_until - time.monotonic() < RESTART_MIN:
                                give_up = True  # what is there is shown as it stands
                                continue
                            restarts += 1
                            if state["refused"]:
                                raise ShotError(state["refused"], 422) from None
                            if state["next"]:
                                await goto_follow(state["next"])
                            try:
                                await page.wait_for_load_state("load", timeout=int(LOAD_WAIT * 1000))
                            except (PwTimeout, PwError):
                                pass
                            await quiet(0.0, LOAD_QUIET_MAX, LOAD_QUIET)

                canvas, h, cut, share = await attempt(1.0)
                retake = False
                verdict = await asyncio.to_thread(blank_verdict, canvas, share)
                if verdict["refuse"]:
                    # a page of 3 windows or more that is mostly flat colour, or whose end is: not finished loading. One more walk with every wait doubled.
                    say("info", f"picture looks unfinished ({verdict['rule']}): one more walk with every wait doubled")
                    if work_until - time.monotonic() >= RESTART_MIN:
                        retake = True
                        canvas2, h2, cut2, share2 = await attempt(RETRY_FACTOR)
                        v2 = await asyncio.to_thread(blank_verdict, canvas2, share2)
                        if share2 < share or (verdict["refuse"] and not v2["refuse"]):
                            canvas, h, cut, share, verdict = canvas2, h2, cut2, share2, v2
                        else:
                            verdict = await asyncio.to_thread(blank_verdict, canvas, share)
                    if verdict["refuse"]:
                        raise ShotError(BLANK, 504, f"rule: {verdict['rule']}; blank share {share:.2f} of {canvas.height} px; flat end {verdict['flat_end_px']} px")
                buf = io.BytesIO()
                canvas.save(buf, "PNG")
                out = Shot(buf.getvalue())
                out.cut, out.page_height, out.blank_share, out.lighter, out.engine = cut, h, round(share, 3), lighter, engine
                if report:
                    end = time.monotonic()
                    report({"load_s": round(marks["load"] - t_start, 1), "walk_s": round(marks["walk"] - marks["load"], 1), "shot_s": round(end - marks["walk"], 1),
                            "requests": live["requests"], "inflight_at_shot": live["at_shot"], "restarts": restarts, "retake": retake, "blank_share": out.blank_share, "flat_end_px": verdict["flat_end_px"], "blank_rule": verdict["rule"] or "none", "lighter": lighter, "engine": engine, "crashes": len(crashes), "second_clock_s": mode.get("second_clock")})
                return out
            finally:
                try:
                    await browser.close()
                except Exception as e:  # noqa: BLE001  a browser that has crashed may not close cleanly; the error that matters is the one that is being raised
                    _log.warning("browser close failed: %s", _detail(e))

    first_engine = "chromium" if "chromium" in sw else "webkit"  # the first try is WebKit for everybody; the operator's switch chromium forces Chromium

    async def run_once(second: bool):
        """The first try: the usual way with the first engine. The second try, after a crash: Chromium (the usual way) when it is installed, else the lighter WebKit."""
        if not second:
            return await body(first_engine, False)
        if first_engine != "chromium":
            try:
                return await body("chromium", False)
            except NotInstalled:
                say("info", "Chromium is not installed: the second try is the lighter WebKit way")
        return await body("webkit", True)

    try:
        for lighter in (False, True):  # `lighter` here is the number of the try: False the first, True the second
            if lighter:
                # the second try has a clock of its own, whatever the first used (a first try that crashes late must not starve it), inside the one stated limit
                work_until = min(time.monotonic() + SECOND_TRY_CLOCK, t_start + stated_limit(budget) - MARGIN)
                mode["second_clock"] = round(work_until - time.monotonic(), 1)
                step_once(5)
            say("info", f"try {2 if lighter else 1}{', second way' if lighter else ''} starts after {time.monotonic() - t_start:.1f}s engine={first_engine if not lighter else 'chromium, else webkit lighter'}{' switches=' + ','.join(sorted(sw)) if sw else ''} {memory_facts(os.getpid(), srv)}")
            try:
                return await _attempt(run_once, lighter)
            except (PwError, ShotError) as e:
                if not _crashed(e):
                    raise
                crashes.append(e.detail if isinstance(e, ShotError) else _detail(e))
                say("warning", f"page process crashed ({mode.get('engine', first_engine)}{', lighter' if mode.get('lighter') else ''}, {'second' if lighter else 'first'} try): step={max(shown, default=2)} part={prog['part']} secs={time.monotonic() - t_start:.1f} "
                                f"rss_mb={_tree_rss_mb(os.getpid())} {memory_facts(os.getpid(), srv)} real error: {crashes[-1]}")
                if lighter or "one" in sw:
                    raise ShotError(HEAVY, 502, " | ".join(crashes)) from None
        raise ShotError(HEAVY, 502, " | ".join(crashes))  # not reached
    finally:
        await client.aclose()
