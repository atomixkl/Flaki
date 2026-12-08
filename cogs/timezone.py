import discord
from datetime import datetime
from zoneinfo import ZoneInfo
from discord.ext import commands
from discord import app_commands
from jeisony import set_guild_timezone, is_valid_timezone, get_guild_timezone

class timezone(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="set_timezone", description="Змініть часовий пояс на сервері")
    @app_commands.describe(часовий_пояс = 'Введіть ваш "Континет/Столиця"')
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def set_timezone(self, interaction: discord.Interaction, часовий_пояс: str):

        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("Ви немаєте прав, щоб застосовувати цю команду", ephemeral=True)

        чистийчп = часовий_пояс.strip()

        if not is_valid_timezone(чистийчп):
            return await interaction.response.send_message("Введено не правильний часовий пояс. Приклад: Континент/Столиця", ephemeral=True)
        
        час = datetime.now(ZoneInfo(чистийчп)).strftime("%H:%M")
        set_guild_timezone(interaction.guild.id, чистийчп)

        try:
            lcanal = лоґ_канал(interaction.guild)
            if lcanal:
                embed = discord.Embed(description=f"Було змінено часовий пояс на {чистийчп}", color=discord.Color.from_str("#344feb"))
                await lcanal.send(embed=embed)
        except discord.Forbidden:
                pass

        await interaction.response.send_message(f"Успішно змінено часовий пояс: {чистийчп}. Зараз {час}", ephemeral=True)

    
    @app_commands.command(name="get_timezone", description="Отримайте часовий пояс на сервері")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def get_timezone(self, interaction: discord.Interaction):

        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("Ви немаєте прав, щоб застосовувати цю команду", ephemeral=True)

        часовий_пояс = get_guild_timezone(interaction.guild.id)
        час = datetime.now(ZoneInfo(часовий_пояс)).strftime("%H:%M")
        await interaction.response.send_message(f"Часовий пояс на сервері: {часовий_пояс}. Зараз: {час}", ephemeral=True)


async def setup(bot):
    await bot.add_cog(timezone(bot))