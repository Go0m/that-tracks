import asyncio
import tempfile
import unittest
from pathlib import Path

from watchdog import ReadyFile, Watchdog

TIMEOUT = 0.05


class WatchdogTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.calls = 0

        async def expire():
            self.calls += 1

        self.watchdog = Watchdog(TIMEOUT, expire)

    async def test_expires_when_down_past_the_timeout(self):
        self.watchdog.down()
        await asyncio.sleep(TIMEOUT * 3)
        self.assertEqual(self.calls, 1)

    async def test_up_before_the_timeout_cancels(self):
        self.watchdog.down()
        await asyncio.sleep(TIMEOUT / 2)
        self.watchdog.up()
        await asyncio.sleep(TIMEOUT * 2)
        self.assertEqual(self.calls, 0)

    async def test_repeated_down_keeps_the_first_deadline(self):
        self.watchdog.down()
        await asyncio.sleep(TIMEOUT / 2)
        self.watchdog.down()
        await asyncio.sleep(TIMEOUT * 0.75)
        self.assertEqual(self.calls, 1)

    async def test_up_without_down(self):
        self.watchdog.up()
        await asyncio.sleep(TIMEOUT * 2)
        self.assertEqual(self.calls, 0)


class ReadyFileTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "ready"

    def test_exists_only_while_up(self):
        ready_file = ReadyFile(str(self.path))
        self.assertFalse(self.path.exists())
        ready_file.up()
        ready_file.up()
        self.assertTrue(self.path.exists())
        ready_file.down()
        ready_file.down()
        self.assertFalse(self.path.exists())

    def test_a_file_left_by_a_crash_goes_at_the_start(self):
        self.path.touch()
        ReadyFile(str(self.path))
        self.assertFalse(self.path.exists())

    def test_does_nothing_without_a_path(self):
        ready_file = ReadyFile(None)
        ready_file.up()
        ready_file.down()


if __name__ == "__main__":
    unittest.main()
