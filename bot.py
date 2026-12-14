import os
import sys

import discord
from discord.ext import commands

from links import build_reply, clean_urls

TOKEN = os.environ.get("DISCORD_TOKEN")
if not TOKEN:
    sys.exit("DISCORD_TOKEN not set")

COOLDOWN_SECONDS = 10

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


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    cleaned = clean_urls(message.content)
    if not cleaned:
        return

    if cooldown.get_bucket(message).update_rate_limit():
        return

    # No previews: the original already has them, and its spoilers do not carry over.
    await message.reply(build_reply(cleaned), mention_author=False, suppress_embeds=True)


bot.run(TOKEN)
