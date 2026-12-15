import asyncio
import unittest

from watchdog import Watchdog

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
        self.assertTrue(self.watchdog.expired)

    async def test_up_before_the_timeout_cancels(self):
        self.watchdog.down()
        await asyncio.sleep(TIMEOUT / 2)
        self.watchdog.up()
        await asyncio.sleep(TIMEOUT * 2)
        self.assertEqual(self.calls, 0)
        self.assertFalse(self.watchdog.expired)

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


if __name__ == "__main__":
    unittest.main()
