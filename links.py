"""Finds links with tracking parameters and builds the reply. No Discord here,
so the tests need only the standard library."""

import re
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "gclid", "fbclid", "mc_cid", "mc_eid", "igshid", "si",
}

# Stops at whitespace and the brackets Discord and markdown wrap links in.
# Balanced parentheses inside the URL are kept (Wikipedia titles).
URL_REGEX = re.compile(r"https?://(?:[^\s<>()\[\]]|\([^\s()]*\))+")
TRAILING_PUNCTUATION = ".,!?;:'\""

DISCORD_MESSAGE_LIMIT = 2000
HEADER = "Link dirtier than that d. Here's the clean version:"
FOOTER = "\nThink before you link, people!"
TOO_LONG = " (link too long to repost)"
OVERFLOW = " (and more)"


def clean_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.query:
        return url

    query = parse_qsl(parsed.query, keep_blank_values=True)
    cleaned_query = [(k, v) for k, v in query if k.lower() not in TRACKING_PARAMS]

    if len(cleaned_query) == len(query):
        return url

    return urlunparse(parsed._replace(query=urlencode(cleaned_query)))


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


def build_reply(cleaned: list[str]) -> str:
    lines = [HEADER]
    for i, url in enumerate(cleaned):
        line = f" {url}"
        # Every URL but the last leaves room for OVERFLOW after it.
        tail = [FOOTER] if i == len(cleaned) - 1 else [OVERFLOW, FOOTER]
        if len("\n".join(lines + [line] + tail)) > DISCORD_MESSAGE_LIMIT:
            lines.append(TOO_LONG if len(lines) == 1 else OVERFLOW)
            break
        lines.append(line)
    lines.append(FOOTER)
    return "\n".join(lines)
