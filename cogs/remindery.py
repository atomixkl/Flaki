import discord
from discord.ext import commands
from discord import app_commands

class remindery(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="reminders", description="Керуйте нагадуванями на сервері")
    @app_commands.describe()
    @app_commands.choices(whattodo=[
        app_commands.Choice(name="Додати нагадування", value="addreminder"),
        app_commands.Choice(name="Список нагадувань", value="reminders"),
        app_commands.Choice(name="Видалити нагадування", value="removereminder")

    ])
    async def reminders(self, interaction: discord.Interaction, whattodo: app_commands.Choice[str], канал: discord.TextChannel | None = None):
        pass


async def setup(bot):
    await bot.add_cog(remindery(bot))