### Imports ###
import os
from collections import Counter
from typing import Optional
import discord
from discord.ext import commands
from dotenv import load_dotenv


### Constants ###
PIN_LIMIT = 250 # Discord's updated hard cap for pinned messages per channel.
COOLDOWN = 5 # Prevent spamming.
TOP_PINNERS = 5 # How many of the busiest pin authors to name in the reply.


### Logic ###
async def get_pin_authors(channel):
    # channel: The Channel whose pinned messages are tallied.

    authors = Counter()
    async for message in channel.pins(limit=PIN_LIMIT): # Iterates through the pinned messages.
        authors[message.author.display_name] += 1 # Who wrote the pinned message, not who pinned it.

    return authors


def top_pinners_text(authors: Counter) -> str: # Render the busiest authors as "Name (N pinned)", most pins first.
    entries = [f"{name} ({count} pinned)\n" for name, count in authors.most_common(TOP_PINNERS)]

    if len(entries) == 1:
        return entries[0]

    head = ", ".join(entries[:-1]) # Everything but the last gets comma separated.

    return f"{head} and {entries[-1]}"


async def get_category_authors(ctx, category): # Tally every readable Channel of the Category into one Counter.
    authors = Counter()
    scanned = 0
    skipped = 0

    for channel in category.text_channels:
        if not channel.permissions_for(ctx.author).read_message_history: # Never report a Channel the caller cannot see.
            continue

        try:
            authors += await get_pin_authors(channel)
            scanned += 1
        except (discord.Forbidden, discord.HTTPException): # The bot itself is locked out of this one.
            skipped += 1

    return authors, scanned, skipped


def category_pins_message(category, authors: Counter, scanned: int, skipped: int) -> str: # Reply for a whole Category.
    if not scanned:
        return f"[WARNING] There is no channel in {category.name} that I can read for you."

    count = sum(authors.values())
    noun = "message" if count == 1 else "messages"
    channel_noun = "channel" if scanned == 1 else "channels"

    message = f"There are currently {count} pinned {noun} across {scanned} {channel_noun} in {category.name}."

    if authors:
        message += f" The following users have the most pinned messages in this category: \n{top_pinners_text(authors)}."

    if skipped:
        skipped_noun = "channel" if skipped == 1 else "channels"
        message += f" [WARNING] Skipped {skipped} {skipped_noun} I cannot read."

    return message


def pin_count_message(authors: Counter) -> str: # Return the message which will be printed to the channel.
    count = sum(authors.values())
    noun = "message" if count == 1 else "messages"
    remaining_pins = PIN_LIMIT - count

    if remaining_pins > 0:
        message = f"There are currently {count} pinned {noun} in this channel. You can pin {remaining_pins} more."
    else:
        message = (f"There are currently {count} pinned {noun} in this channel."
                   f"[WARNING] You have reached the pin limit of {PIN_LIMIT}.")

    if authors: # An empty Channel has nobody to name.
        message += f" The following users have the most pinned messages in this channel: {top_pinners_text(authors)}."

    return message


### Core ###
def main():
    load_dotenv() # Load environment variables from the .env file.

    token = os.getenv("DISCORD_TOKEN") # Get the bot token from the environment variables.
    if not token:
        raise ValueError("[ERROR] DISCORD_TOKEN not found in environment variables.")

    intents = discord.Intents.default() # Create a new Intents object with default settings.
    intents.message_content = True # Enable the message content intent.

    bot = commands.Bot(command_prefix="!", intents=intents, allowed_mentions=discord.AllowedMentions.none())

    @bot.event
    async def on_ready():
        print(f"[SYSTEM] Logged in as {bot.user}")


    @bot.event
    async def setup_hook(): # Registers the slash Commands with Discord once, before the gateway connects.
        synced = await bot.tree.sync() # What earns the Supports Commands badge on the bot's profile card.
        print(f"[SYSTEM] Synced {len(synced)} slash commands.")


    @bot.hybrid_command(name="pins", description="Count the pinned messages in this channel, or across a category.")
    @discord.app_commands.describe(category="Sweep every channel in this category instead of just this one.")
    @commands.cooldown(1, COOLDOWN, commands.BucketType.channel)
    async def pins(ctx, *, category: Optional[discord.CategoryChannel] = None):
        await ctx.defer() # Discord drops a slash Command that is not answered within 3 seconds.

        try:
            if category is None:
                message = pin_count_message(await get_pin_authors(ctx.channel))
            else:
                tally = await get_category_authors(ctx, category)
                message = category_pins_message(category, *tally)
        except discord.Forbidden:
            await ctx.send("[BOT] I don't have permission to view pinned messages in this channel.")
        except discord.HTTPException as e:
            await ctx.send(f"[BOT] An error occurred while fetching pinned messages: {e}")
        else:
            await ctx.send(message)


    @bot.event
    async def on_command_error(ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"[BOT] Command is on cooldown, try again in {error.retry_after:.0f}s.")
        elif isinstance(error, commands.BadArgument): # A Category name that did not resolve.
            await ctx.send("[BOT] I could not find a category by that name.")
        elif isinstance(error, commands.CommandNotFound): # For any other command that starts with '!'.
            pass
        else: # Anything else that still reaches the library's default logger.
            raise error

    bot.run(token)


### Execution ###
if __name__ == "__main__":
    main()


"""
~ Notes ~
• Needs a .env beside this module holding DISCORD_TOKEN.
"""
