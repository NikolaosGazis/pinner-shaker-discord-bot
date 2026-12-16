# Commands `{/}`

A bot that displays the amount of pins in a channel.

The prefix is `!`, and `pins` also works as a slash Command.

• `!pins` or `/pins`: Counts the pinned messages in the current Channel, reports how many
  pins are left before Discord's cap of 250, and names the three users whose messages are
  pinned most often there.
• `!pins <category>` or `/pins category:<name>`: The same tally added up across every text
  Channel of that Category. Channels you cannot read yourself are left out.
• `!help`: Lists the available commands. Comes from discord.py itself, not from `bot.py`.
  `!help pins` prints the entry for a single Command.
