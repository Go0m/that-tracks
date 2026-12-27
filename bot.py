import os
import random
import sys

import discord
from discord.ext import commands

from links import OPENERS, build_reply, clean_urls
from watchdog import ReadyFile, Watchdog

TOKEN = os.environ.get("DISCORD_TOKEN")
if not TOKEN:
    sys.exit("DISCORD_TOKEN not set")

COOLDOWN_SECONDS = 10
# discord.py retries a failed resume without end. Exiting instead lets the
# supervisor restart the bot, which identifies fresh.
RECONNECT_TIMEOUT_SECONDS = 300

intents = discord.Intents.none()
intents.guilds = True
intents.guild_messages = True
intents.message_content = True

# The reply repeats what users posted, so it must not ping anyone.
bot = discord.Client(intents=intents, allowed_mentions=discord.AllowedMentions.none())

# One reply per channel per COOLDOWN_SECONDS.
cooldown = commands.CooldownMapping.from_cooldown(
    1, COOLDOWN_SECONDS, commands.BucketType.channel
)


async def give_up():
    print(f"Disconnected for {RECONNECT_TIMEOUT_SECONDS} s, exiting", flush=True)
    # bot.close() would wait out discord.py's reconnect backoff, which grows to minutes.
    os._exit(1)


watchdog = Watchdog(RECONNECT_TIMEOUT_SECONDS, give_up)
ready_file = ReadyFile(os.environ.get("READY_FILE"))


@bot.event
async def on_ready():
    watchdog.up()
    ready_file.up()
    print(f"Logged in as {bot.user}")


@bot.event
async def on_resumed():
    watchdog.up()
    ready_file.up()


@bot.event
async def on_disconnect():
    watchdog.down()
    ready_file.down()


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    cleaned = clean_urls(message.content)
    if not cleaned:
        return

    if cooldown.get_bucket(message).update_rate_limit():
        return

    reply = build_reply(cleaned, random.choice(OPENERS))
    # No previews: the original already has them, and its spoilers do not carry over.
    await message.reply(reply, mention_author=False, suppress_embeds=True)


bot.run(TOKEN)
