"""A bounded line for the slow reading: N at once, the others wait in order and are told their place."""
from __future__ import annotations

import asyncio
from collections import deque
from typing import Callable


class Gate:
    def __init__(self, slots: int):
        self.slots = slots
        self.running = 0
        self.waiting: deque[tuple[asyncio.Future, Callable[[int], None] | None]] = deque()

    def _tell(self) -> None:
        for i, (_, notify) in enumerate(self.waiting, start=1):
            if notify:
                notify(i)

    async def acquire(self, notify: Callable[[int], None] | None = None) -> None:
        if self.running < self.slots and not self.waiting:
            self.running += 1
            return
        fut = asyncio.get_running_loop().create_future()
        entry = (fut, notify)
        self.waiting.append(entry)
        self._tell()
        try:
            await fut
        except asyncio.CancelledError:
            if entry in self.waiting:
                self.waiting.remove(entry)
                self._tell()
            elif fut.done() and not fut.cancelled():
                self.release()  # the slot was handed over just as we left
            raise

    def release(self) -> None:
        while self.waiting:
            fut, _ = self.waiting.popleft()
            if not fut.done():
                fut.set_result(None)  # the slot goes straight to the next one
                self._tell()
                return
        self.running = max(0, self.running - 1)
