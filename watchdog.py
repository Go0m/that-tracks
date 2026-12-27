"""Gives up on a connection that stays down, and tells a health check whether it
is up. No Discord here, so the tests need only the standard library."""

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path


class ReadyFile:
    """A file that exists while the connection is up. Without a path, no file."""

    def __init__(self, path: str | None):
        self.path = Path(path) if path else None
        # One left by a crash would say ready before the bot is.
        self.down()

    def up(self) -> None:
        if self.path:
            self.path.touch()

    def down(self) -> None:
        if self.path:
            self.path.unlink(missing_ok=True)


class Watchdog:
    """Awaits expire once down() has gone timeout seconds without an up()."""

    def __init__(self, timeout: float, expire: Callable[[], Awaitable[None]]):
        self.timeout = timeout
        self.expire = expire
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
        await self.expire()
