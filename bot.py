import os
import re
import sys
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

import discord
from discord.ext import commands

TOKEN = os.environ.get("DISCORD_TOKEN")
if not TOKEN:
    sys.exit("DISCORD_TOKEN not set")

# Stripped from every host.
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "gclid", "fbclid", "mc_cid", "mc_eid", "igshid",
}

# Stripped only on the hosts that use them for tracking, matched by domain
# suffix; elsewhere the same name can be a real parameter.
HOST_PARAMS = {
    "youtube.com": {"si"},
    "youtu.be": {"si"},
    "spotify.com": {"si"},
}

# Stops at whitespace and the brackets Discord and markdown wrap links in.
# Balanced parentheses inside the URL are kept (Wikipedia titles).
URL_REGEX = re.compile(r"https?://(?:[^\s<>()\[\]]|\([^\s()]*\))+")
TRAILING_PUNCTUATION = ".,!?;:'\""

DISCORD_MESSAGE_LIMIT = 2000
COOLDOWN_SECONDS = 10

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# One reply per channel per COOLDOWN_SECONDS.
cooldown = commands.CooldownMapping.from_cooldown(
    1, COOLDOWN_SECONDS, commands.BucketType.channel
)


def tracking_params_for(host: str) -> set[str]:
    host = host.lower()
    params = set(TRACKING_PARAMS)
    for domain, extra in HOST_PARAMS.items():
        if host == domain or host.endswith("." + domain):
            params |= extra
    return params


def clean_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.query:
        return url

    params = tracking_params_for(parsed.hostname or "")
    query = parse_qsl(parsed.query, keep_blank_values=True)
    cleaned_query = [(k, v) for k, v in query if k.lower() not in params]

    if len(cleaned_query) == len(query):
        return url

    return urlunparse(parsed._replace(query=urlencode(cleaned_query)))


def find_urls(text: str) -> list[str]:
    return [m.rstrip(TRAILING_PUNCTUATION) for m in URL_REGEX.findall(text)]


def build_reply(cleaned: list[str]) -> str:
    header = "Link dirtier than that d. Here's the clean version:"
    footer = "\nThink before you link, people!"
    lines = [header]
    for url in cleaned:
        line = f" {url}"
        if len("\n".join(lines + [line, footer])) > DISCORD_MESSAGE_LIMIT:
            if len(lines) == 1:
                lines.append(" (link too long to repost)")
            else:
                lines.append(" (and more)")
            break
        lines.append(line)
    lines.append(footer)
    return "\n".join(lines)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.event
async def on_message(message: discord.Message):
    await bot.process_commands(message)

    if message.author.bot:
        return

    cleaned = []
    for url in find_urls(message.content):
        new_url = clean_url(url)
        if new_url != url:
            cleaned.append(new_url)

    if not cleaned:
        return

    if cooldown.get_bucket(message).update_rate_limit():
        return

    await message.reply(build_reply(cleaned), mention_author=False)


bot.run(TOKEN)
