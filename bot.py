### Libraries/Packages ###
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv


### Functions ###
async def get_pin_count(ctx): #! Async helps with awaiting for the API call to Discord.
    # Ctx: Context of the Commands given.
    pinned = await ctx.channel.pins(limit=250) # Easy access to the pinned messages - 'limit' is needed due to the library's hard cap.
    count = len(pinned)
    noun = "message" if count == 1 else "messages" # Grammar.
    await ctx.send(f"This channel has {count} pinned {noun}, with {250-count} available.")


### Core ###
def main():
    load_dotenv() # Loads the token .env file.
    
    intents = discord.Intents.default() # Default.
    intents.message_content = True # The bot can read the content of messages.
    
    bot = commands.Bot(command_prefix="!", intents=intents)
    
    @bot.event
    async def on_ready(): # Terminal message.
        print(f"Logged in as {bot.user}")
    
    @bot.command(name="pins")
    async def pins(ctx):
        await get_pin_count(ctx)
    
    bot.run(os.getenv("DISCORD_TOKEN"))


### Execute the Program ###
if __name__ == "__main__":
    main()
