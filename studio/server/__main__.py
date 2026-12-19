"""python -m server  ->  start on PORT (default 8620; the next free port if taken)."""
from __future__ import annotations

import os
import socket
import sys

from . import config


def free_port(host: str, start: int) -> int:
    for p in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((host, p))
                return p
            except OSError:
                continue
    raise SystemExit("No free port between %d and %d." % (start, start + 49))


def main() -> None:
    import uvicorn
    token = config.token()
    host = os.environ.get("HOST") or ("0.0.0.0" if token else "127.0.0.1")
    wanted = int(os.environ.get("PORT", "8620"))
    port = wanted if os.environ.get("PORT_STRICT") else free_port(host, wanted)
    url = f"http://127.0.0.1:{port}"
    print(f"Lean Design Studio: {url}", flush=True)
    print(f"Add it to Claude Code:  claude mcp add --transport http lean-design {url}/mcp" + (' --header "Authorization: Bearer $LEAN_TOKEN"' if token else ""), flush=True)
    if not token and host != "127.0.0.1":
        print("Warning: no LEAN_TOKEN and not bound to 127.0.0.1. Set LEAN_TOKEN before you open this to a network.", file=sys.stderr, flush=True)
    uvicorn.run("server.app:app", host=host, port=port, log_level=os.environ.get("LOG_LEVEL", "info"))


if __name__ == "__main__":
    main()
