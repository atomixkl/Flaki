import discord
import asyncio
from discord.ext import commands
from discord import app_commands

class na_shos(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="set_greetings", description="Налаштуйте канали івентів")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def set_events(self, interaction: discord.Interaction):
        await interaction.response.send_message("Готово", ephemeral=True)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        await asyncio.sleep(30)

        canal = member.guild.system_channel
        if canal:
            await canal.send(f"Вітаємо {member.mention} на сервері! :3")

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):

        if before.content == after.content:
            return



async def setup(bot):
    await bot.add_cog(na_shos(bot))