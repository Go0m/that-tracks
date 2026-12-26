"""Finds links with tracking parameters and builds the reply. No Discord here,
so the tests need only the standard library."""

import re
from urllib.parse import unquote_plus, urlparse, urlunparse

TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "gclid", "fbclid", "mc_cid", "mc_eid", "igshid", "si",
}

# Stops at whitespace and the brackets Discord and markdown wrap links in.
# Balanced parentheses inside the URL are kept (Wikipedia titles).
URL_REGEX = re.compile(r"https?://(?:[^\s<>()\[\]]|\([^\s()]*\))+")
TRAILING_PUNCTUATION = ".,!?;:'\""

DISCORD_MESSAGE_LIMIT = 2000
# Each reply starts with one of these.
OPENERS = (
    "Link dirtier than that d:",
    "Think before you link:",
    "Wash your links:",
    "Your link had fleas:",
    "This one showered:",
    "Same link, fewer narcs:",
    "Minus the spyware:",
    "The algorithm didn't need to know:",
    "Link hygiene, people:",
    "Deloused:",
    "Wiped front to back:",
    "You dropped this, I cleaned it:",
)
TOO_LONG = " (link too long to repost)"
OVERFLOW = " (and more)"


def is_tracking(param: str) -> bool:
    return unquote_plus(param.split("=", 1)[0]).lower() in TRACKING_PARAMS


def clean_url(url: str) -> str:
    """The URL without tracking parameters. The parameters it keeps stay as
    posted, since re-encoding them can change what the link points at."""
    parsed = urlparse(url)
    if not parsed.query:
        return url

    params = parsed.query.split("&")
    kept = [p for p in params if not is_tracking(p)]

    if len(kept) == len(params):
        return url

    return urlunparse(parsed._replace(query="&".join(p for p in kept if p)))


def find_urls(text: str) -> list[str]:
    return [m.rstrip(TRAILING_PUNCTUATION) for m in URL_REGEX.findall(text)]


def clean_urls(text: str) -> list[str]:
    """The cleaned form of each URL in text that had tracking parameters."""
    cleaned = []
    for url in find_urls(text):
        try:
            new_url = clean_url(url)
        except ValueError:
            # urlparse rejects some hosts, such as one with a fullwidth slash.
            continue
        if new_url != url:
            cleaned.append(new_url)
    return cleaned


def build_reply(cleaned: list[str], opener: str) -> str:
    lines = [opener]
    for i, url in enumerate(cleaned):
        line = f" {url}"
        # Every URL but the last leaves room for OVERFLOW after it.
        tail = [] if i == len(cleaned) - 1 else [OVERFLOW]
        if len("\n".join(lines + [line] + tail)) > DISCORD_MESSAGE_LIMIT:
            lines.append(TOO_LONG if len(lines) == 1 else OVERFLOW)
            break
        lines.append(line)
    return "\n".join(lines)
