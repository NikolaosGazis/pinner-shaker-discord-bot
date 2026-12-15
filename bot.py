### Imports ###
import os
from collections import Counter
import discord
from discord.ext import commands
from dotenv import load_dotenv


### Constants ###
PIN_LIMIT = 250 # Discord's updated hard cap for pinned messages per channel.
COOLDOWN = 5 # Prevent spamming.
TOP_PINNERS = 3 # How many of the busiest pin authors to name in the reply.


### Logic ###
async def get_pin_authors(ctx):
    # ctx: Context of the Command, which includes information about the channel.

    authors = Counter()
    async for message in ctx.channel.pins(limit=PIN_LIMIT): # Iterates through the pinned messages.
        authors[message.author.display_name] += 1 # Who wrote the pinned message, not who pinned it.

    return authors


def top_pinners_text(authors: Counter) -> str: # Render the busiest authors as "Name (N pinned)", most pins first.
    entries = [f"{name} ({count} pinned)" for name, count in authors.most_common(TOP_PINNERS)]

    if len(entries) == 1:
        return entries[0]

    head = ", ".join(entries[:-1]) # Everything but the last gets comma separated.

    return f"{head} and {entries[-1]}"


def pin_count_message(authors: Counter) -> str: # Return the message which will be printed to the channel.
    count = sum(authors.values())
    noun = "message" if count == 1 else "messages"
    remaining_pins = PIN_LIMIT - count

    if remaining_pins > 0:
        message = f"[INFO] There are currently {count} pinned {noun} in this channel. You can pin {remaining_pins} more."
    else:
        message = (f"[INFO] There are currently {count} pinned {noun} in this channel."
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


    @bot.hybrid_command(name="pins", description="Count the pinned messages in this channel.")
    @commands.cooldown(1, COOLDOWN, commands.BucketType.channel)
    async def pins(ctx):
        await ctx.defer() # Discord drops a slash Command that is not answered within 3 seconds.

        try:
            authors = await get_pin_authors(ctx)
        except discord.Forbidden:
            await ctx.send("[BOT] I don't have permission to view pinned messages in this channel.")
        except discord.HTTPException as e:
            await ctx.send(f"[BOT] An error occurred while fetching pinned messages: {e}")
        else:
            await ctx.send(pin_count_message(authors))


    @bot.event
    async def on_command_error(ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"[BOT] Command is on cooldown, try again in {error.retry_after:.0f}s.")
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
