import unittest

from links import (
    DISCORD_MESSAGE_LIMIT, OPENERS, TOO_LONG, build_reply, clean_url, clean_urls, find_urls,
)


class CleanUrl(unittest.TestCase):
    def test_strips_tracking_and_keeps_the_rest(self):
        self.assertEqual(
            clean_url("https://example.com/a?id=1&utm_source=x&si=y"),
            "https://example.com/a?id=1",
        )

    def test_leaves_a_clean_url_as_it_was(self):
        url = "https://example.com/a?flag&b=%20"
        self.assertEqual(clean_url(url), url)

    def test_keeps_the_other_parameters_as_posted(self):
        self.assertEqual(
            clean_url("https://example.com/a?flag&utm_source=x&b=%20&c=a+b&d=%ff#top"),
            "https://example.com/a?flag&b=%20&c=a+b&d=%ff#top",
        )

    def test_matches_an_encoded_or_capitalised_name(self):
        self.assertEqual(
            clean_url("https://example.com/?utm%5Fsource=x&UTM_Medium=y&id=1"),
            "https://example.com/?id=1",
        )

    def test_drops_empty_parameters_left_behind(self):
        self.assertEqual(
            clean_url("https://example.com/?id=1&&utm_source=x&"),
            "https://example.com/?id=1",
        )
        self.assertEqual(clean_url("https://example.com/?&utm_source=x"), "https://example.com/")


class FindUrls(unittest.TestCase):
    def test_stops_at_angle_brackets_and_trailing_punctuation(self):
        self.assertEqual(
            find_urls("see <https://example.com/a?utm_source=x>, and https://example.com/b."),
            ["https://example.com/a?utm_source=x", "https://example.com/b"],
        )

    def test_keeps_balanced_parentheses(self):
        self.assertEqual(
            find_urls("(https://en.wikipedia.org/wiki/Foo_(bar))"),
            ["https://en.wikipedia.org/wiki/Foo_(bar)"],
        )


class CleanUrls(unittest.TestCase):
    def test_returns_only_urls_that_changed(self):
        self.assertEqual(
            clean_urls("https://example.com/?utm_source=x https://example.com/clean"),
            ["https://example.com/"],
        )

    def test_skips_a_host_urlparse_rejects(self):
        # U+FF0F, a fullwidth slash, normalises to "/".
        self.assertEqual(
            clean_urls("https://a／b.example/?utm_source=x https://example.com/?utm_source=x"),
            ["https://example.com/"],
        )


class BuildReply(unittest.TestCase):
    def test_puts_the_opener_first_then_each_url(self):
        self.assertEqual(
            build_reply(["https://example.com/a", "https://example.com/b"], "Hi:"),
            "Hi:\n https://example.com/a\n https://example.com/b",
        )

    def test_stays_within_the_limit_when_urls_are_left_out(self):
        base = "https://example.com/"
        for opener in OPENERS:
            # Around the length where the first URL fits but the overflow marker does not.
            for length in range(1930, 2000):
                long_url = base + "a" * (length - len(base))
                reply = build_reply([long_url, "https://example.com/b"], opener)
                self.assertLessEqual(len(reply), DISCORD_MESSAGE_LIMIT, (opener, length))

    def test_a_url_too_long_for_any_reply(self):
        reply = build_reply(["https://example.com/" + "a" * DISCORD_MESSAGE_LIMIT], OPENERS[0])
        self.assertIn(TOO_LONG, reply)
        self.assertLessEqual(len(reply), DISCORD_MESSAGE_LIMIT)


if __name__ == "__main__":
    unittest.main()
