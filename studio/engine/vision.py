"""Gemini Decision 2 and the Gemini text models: one small client.

Decision 2 takes one picture and many questions in one call and answers each with probabilities.
A question is {"type": "choice", "instructions": str, "criteria": {key: text}}, {"type": "noul", ...}
or {"type": "score", ...}. `Decider.ask` splits a long list of questions into calls of at most 900."""
import base64
import io
import os
import json
import logging
import re
import sys
import threading
import time
import urllib.error
import urllib.request

from .paths import USER_DATA, gemini_key

DECISION_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
TEXT_URL = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
DECISION_MODEL = "gemini-decision-2"
DOLLARS_PER_INPUT_TOKEN = 1e-7      # the price used for Decision 2; the bill is the check
THINKING = os.environ.get("STUDIO_WRITER_THINKING", "low")   # low, medium or high: how long the writing model thinks
MAX_QUESTIONS = 900
RETRY_CODES = (429, 500, 502, 503, 504)
CALL_TIMEOUT = 90          # seconds one try of a Decision 2 call may wait; the slowest readings wait on this limit; a lower one cuts slow answers, a higher one lengthens the reading
CALL_TRIES = 3             # tries of one call; the worst reading is CALL_TRIES * CALL_TIMEOUT plus the pauses between tries (4 s, then 8 s after an HTTP error, 3 s after a network error)
WRITE_TIMEOUT = 60         # seconds one try of a text-model call (write_json) may wait
WAIT_NOTICE = 15           # seconds a try waits before the running reading says that it waits on Gemini (event "gemini_wait", studio/docs/API.md)
TRACE_FILE = USER_DATA / "gemini-tries.log"   # one line per try; None keeps lines in memory only
log = logging.getLogger("studio.gemini")


class NoKey(RuntimeError):
    pass


def hide_key(text):
    return re.sub(r"AIza[\w-]+", "***", str(text))


def jpeg_base64(image, quality=88):
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, "JPEG", quality=quality)
    return base64.b64encode(buffer.getvalue()).decode()


def _status_of(error):
    """The word that stands for a failed try: 'time-out' or the error class."""
    cause = getattr(error, "reason", error)
    if isinstance(error, TimeoutError) or isinstance(cause, TimeoutError):
        return "time-out"
    return type(error).__name__


STEP_RULES = (("names", "name_frames", "names"), ("names", "settle_twins", "twins"), ("names", "read_media", "media"),
              ("decide", "", "decide"), ("writer", "", "write"))      # (module, start of the function name, step)


def _context():
    """The step that called post and the Decider of that reading, found on the call stack (the call sites pass neither)."""
    frame, found, mine = sys._getframe(2), [], None
    for _ in range(14):
        if frame is None:
            break
        if frame.f_globals.get("__name__") != __name__:
            found.append((frame.f_globals.get("__name__", "?").rsplit(".", 1)[-1], frame.f_code.co_qualname))
        if mine is None:
            for value in list(frame.f_locals.values()):
                if isinstance(value, Decider):
                    mine = value
                    break
        frame = frame.f_back
    for module, name in found:
        for rule_module, start, step in STEP_RULES:
            if module == rule_module and name.startswith(start):
                return step, mine
    return (found[0][0] if found else "other"), mine


class Calls:
    """What the calls of one reading did: one row per try, and a small table per step. Safe to share between threads."""

    def __init__(self):
        self.rows = []                # {"step", "try", "status", "seconds"}
        self.slowest = {}             # step: seconds of the slowest call (all its tries and pauses)
        self.calls = {}               # step: [calls, retries, time-outs]
        self._lock = threading.Lock()

    def add_try(self, step, number, status, seconds):
        row = {"step": step, "try": number, "status": status, "seconds": round(seconds, 2)}
        with self._lock:
            self.rows.append(row)
            counts = self.calls.setdefault(step, [0, 0, 0])
            counts[1] += 1 if number > 1 else 0
            counts[2] += 1 if status == "time-out" else 0
        line = "%s try %d %s %.2fs" % (step, number, status, seconds)
        log.info(line)
        if TRACE_FILE:
            try:
                with open(TRACE_FILE, "a") as handle:
                    handle.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), line))
            except OSError:
                pass

    def add_call(self, step, seconds):
        with self._lock:
            self.calls.setdefault(step, [0, 0, 0])[0] += 1
            self.slowest[step] = max(self.slowest.get(step, 0.0), seconds)

    def table(self):
        """{step: {"calls", "retries", "timeouts", "slowest"}}: calls are posts, retries the tries after a first one, slowest the longest call in seconds."""
        with self._lock:
            return {step: {"calls": c[0], "retries": c[1], "timeouts": c[2], "slowest": round(self.slowest.get(step, 0.0), 2)}
                    for step, c in sorted(self.calls.items())}


LOOSE = Calls()    # the calls that no reading owns (a call made outside a Decider)


def post(url, body, tries=CALL_TRIES, timeout=CALL_TIMEOUT, step=None):
    """POST a JSON body. Returns the answer as a dict, or {"error": text} (the key is never in the text).
    Every try is logged (step, try number, status or 'time-out' or error class, seconds) and counted in the Decider of the reading."""
    key = gemini_key()
    if not key:
        return {"error": "no Gemini key: set GEMINI_API_KEY or fill the key file"}
    found, decider = _context()
    step = step or found
    calls = decider.calls_log if decider is not None else LOOSE
    emit = getattr(decider, "emit", None)
    data = json.dumps(body).encode()
    headers = {"Content-Type": "application/json", "x-goog-api-key": key}
    began = time.monotonic()
    try:
        for attempt in range(tries):
            start = time.monotonic()

            def notice(number=attempt + 1, start=start):
                if emit:
                    try:
                        emit({"gemini_wait": {"step": step, "seconds": round(time.monotonic() - start, 1), "try": number}})
                    except Exception:
                        pass
            timer = threading.Timer(WAIT_NOTICE, notice)
            timer.daemon = True
            timer.start()
            try:
                request = urllib.request.Request(url, data, headers)
                reply = json.load(urllib.request.urlopen(request, timeout=timeout))
                calls.add_try(step, attempt + 1, "200", time.monotonic() - start)
                return reply
            except urllib.error.HTTPError as error:
                calls.add_try(step, attempt + 1, str(error.code), time.monotonic() - start)
                text = hide_key(error.read().decode(errors="replace")[:400])
                if error.code in RETRY_CODES and attempt + 1 < tries:
                    time.sleep(4 * (attempt + 1))
                    continue
                return {"error": "%d %s" % (error.code, text)}
            except Exception as error:  # network trouble: try again, then report
                calls.add_try(step, attempt + 1, _status_of(error), time.monotonic() - start)
                if attempt + 1 < tries:
                    time.sleep(3)
                    continue
                return {"error": hide_key(error)[:200]}
            finally:
                timer.cancel()
    finally:
        calls.add_call(step, time.monotonic() - began)


class Decider:
    """Asks Decision 2 and keeps the bill: tokens, calls, errors. Safe to share between threads."""

    def __init__(self, model=DECISION_MODEL, emit=None):
        self.model = model
        self.emit = emit                  # the stream of the reading: told when a call waits longer than WAIT_NOTICE
        self.calls_log = Calls()          # every try of this reading
        self.tokens = 0
        self.calls = 0
        self.errors = []
        self._lock = threading.Lock()

    def ask(self, image, questions):
        """{question key: answer} for all questions; a missing answer means the call failed (see self.errors)."""
        keys = list(questions)
        answers = {}
        for start in range(0, len(keys), MAX_QUESTIONS):
            part = {k: questions[k] for k in keys[start:start + MAX_QUESTIONS]}
            body = {"model": self.model,
                    "input": [{"type": "image", "mime_type": "image/jpeg", "data": jpeg_base64(image)}],
                    "questions": part}
            reply = post(DECISION_URL, body)
            with self._lock:
                self.calls += 1
                self.tokens += (reply.get("usage") or {}).get("total_input_tokens", 0)
                if reply.get("error"):
                    self.errors.append(hide_key(reply["error"])[:300])
            answers.update(reply.get("answers") or {})
        return answers

    def table(self):
        """The small table per step for the result: {step: {"calls", "retries", "timeouts", "slowest"}}."""
        return self.calls_log.table()

    @property
    def dollars(self):
        return self.tokens * DOLLARS_PER_INPUT_TOKEN


def top(answer, n=3):
    """The n most probable options of a choice answer: [(key, probability)]."""
    if not answer:
        return []
    return sorted(answer["probabilities"].items(), key=lambda item: -item[1])[:n]


TEXT_PRICE = {"default": (0.75e-6, 3.75e-6)}   # dollars per input and per output token of a Flash-class text model
MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200"
FLASH = re.compile(r"^models/(gemini-(\d+(?:\.\d+)*)-flash)$")
_flash_model = []


def newest_flash():
    """The newest Gemini Flash-class model that the live model list of this key answers for generateContent
    (a name like gemini-3.8-flash; lite, tts, image and preview models are not Flash-class here). None when the list fails."""
    if _flash_model:
        return _flash_model[0]
    key = gemini_key()
    best = None
    if key:
        try:
            request = urllib.request.Request(MODELS_URL, headers={"x-goog-api-key": key})
            for m in json.load(urllib.request.urlopen(request, timeout=30)).get("models", []):
                found = FLASH.match(m["name"])
                if found and "generateContent" in m.get("supportedGenerationMethods", []):
                    version = tuple(int(n) for n in found.group(2).split("."))
                    if best is None or version > best[0]:
                        best = (version, found.group(1))
        except Exception:
            best = None
    _flash_model.append(best[1] if best else None)
    return _flash_model[0]


def write_json(model, prompt, image=None, temperature=0.2, thinking=None):
    """Asks a Gemini text model for a JSON answer, with a picture when given. Returns (parsed or None, dollars, error or None)."""
    parts = []
    if image is not None:
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": jpeg_base64(image, 85)}})
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": temperature, "responseMimeType": "application/json",
                                 "thinkingConfig": {"thinkingLevel": thinking or THINKING}}}
    reply = post(TEXT_URL % model, body, timeout=WRITE_TIMEOUT, step="write")
    if reply.get("error"):
        return None, 0.0, hide_key(reply["error"])
    usage = reply.get("usageMetadata") or {}
    price_in, price_out = TEXT_PRICE.get(model, TEXT_PRICE["default"])
    dollars = usage.get("promptTokenCount", 0) * price_in + (
        usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)) * price_out
    try:
        out = reply["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in out if not p.get("thought"))
        return json.loads(text), dollars, None
    except Exception as error:
        return None, dollars, "the text model answered no JSON: %s" % hide_key(error)[:120]
