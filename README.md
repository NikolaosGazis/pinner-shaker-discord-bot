# Pinner Shaker Discord Bot

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat)](LICENSE)

A Discord bot that counts the pinned messages in a channel, shows how many pins are left before Discord's limit of 250, and names the people whose messages are pinned the most.

## Commands

| Command | What it does |
|---|---|
| `!pins` or `/pins` | Counts the pins in the current channel and shows how many are left. |
| `!pins <category>` or `/pins category:<name>` | Adds up the pins across every text channel in a category. |
| `!help` | Lists the available commands. |

A reply looks like this, naming up to five users:

```
There are currently 12 pinned messages in this channel. You can pin 238 more.

The following users have the most pinned messages in this channel:
• dimitris533 (6 pinned)
• JupiterCore (4 pinned)
• VaGucci7 (2 pinned)
```

## How it works

- Pins are credited to the person who **wrote** the message, not the one who pinned it.
- A category count leaves out channels you can't read yourself, so it never reveals anything about hidden channels.
- If the bot can't read a channel in the category, it skips it and tells you how many it skipped.
- `pins` has a 5 second cooldown per channel to prevent spam.

## Running your own copy

The bot's token is private, so you need a bot of your own:

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications) and copy its bot token.
2. On the **Bot** page, turn on **Message Content Intent**. The bot won't start without it.
3. Invite it to your server with the `bot` and `applications.commands` scopes, and the **View Channels**, **Send Messages** and **Read Message History** permissions.
4. Copy `.env.example` to `.env` and set `DISCORD_TOKEN` to your token.
5. Install and run it:

```bash
# Create a virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1   # Windows (PowerShell)
source venv/bin/activate      # macOS / Linux

# Install the requirements
pip install -r requirements.txt

# Start the bot
python bot.py
```

## License
This repository is licensed under the [MIT License](https://github.com/NikolaosGazis/pinner-shaker-discord-bot?tab=MIT-1-ov-file).
