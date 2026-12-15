"""Gives up on a connection that stays down. No Discord here, so the tests need
only the standard library."""

import asyncio
from collections.abc import Awaitable, Callable


class Watchdog:
    """Awaits expire once down() has gone timeout seconds without an up()."""

    def __init__(self, timeout: float, expire: Callable[[], Awaitable[None]]):
        self.timeout = timeout
        self.expire = expire
        self.expired = False
        self._task: asyncio.Task | None = None

    def down(self) -> None:
        # Repeated disconnects while reconnecting keep the first deadline.
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._wait())

    def up(self) -> None:
        if self._task is not None:
            self._task.cancel()
            self._task = None

    async def _wait(self) -> None:
        await asyncio.sleep(self.timeout)
        self.expired = True
        await self.expire()
