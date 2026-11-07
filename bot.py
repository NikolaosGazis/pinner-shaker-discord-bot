### Libraries/Packages ###
import os
import sys
import discord
from discord.ext import commands
from dotenv import load_dotenv


### Constants ###
PIN_LIMIT = 250 # Discord's updated hard cap for pinned messages per channel.
COOLDOWN = 5 # Prevent spamming.


### Functions/Methods ###
async def get_pin_count(ctx): #! Async helps with awaiting for the API call to Discord.
    # ctx: Context of the Command, which includes information about the channel.

    count = 0
    async for _ in ctx.channel.pins(limit=PIN_LIMIT): # Iterates through the pinned messages.
        count += 1

    return count


def pin_count_message(count: int) -> str: # Return the message which will be printed to the channel.
    noun = "message" if count == 1 else "messages"
    remaining_pins = PIN_LIMIT - count

    if remaining_pins > 0:
        return f"There are currently {count} pinned {noun} in this channel. You can pin {remaining_pins} more."
    else:
        return (f"There are currently {count} pinned {noun} in this channel. "
                f"You have reached the pin limit of {PIN_LIMIT}.")


### Core ###
def main():
    load_dotenv() # Load environment variables from the .env file.

    token = os.getenv("DISCORD_TOKEN") # Get the bot token from the environment variables.
    if not token:
        raise ValueError("DISCORD_TOKEN not found in environment variables.")

    intents = discord.Intents.default() # Create a new Intents object with default settings.
    intents.message_content = True # Enable the message content intent.

    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        print(f"[SYSTEM] Logged in as {bot.user}")


    @bot.command(name="pins")
    @commands.cooldown(1, COOLDOWN, commands.BucketType.channel)
    async def pins(ctx):
        try:
            count = await get_pin_count(ctx)
        except discord.Forbidden:
            await ctx.send("I don't have permission to view pinned messages in this channel.")
        except discord.HTTPException as e:
            await ctx.send(f"An error occurred while fetching pinned messages: {e}")
        else:
            await ctx.send(pin_count_message(count))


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


r"""
~ Notes ~
• Activate .venv -> .\.venv\Scripts\Activate.ps1
• Needs a .env beside this module holding DISCORD_TOKEN.
• message_content is a privileged intent, enable it for the application in the Discord Developer Portal too.
"""
