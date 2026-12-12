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
            embed = discord.Embed(description="❌ Ви немаєте прав, щоб застосовувати цю команду", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        чистийчп = часовий_пояс.strip()

        if not is_valid_timezone(чистийчп):
            embed = discord.Embed(description="⚠️ Введено не правильний часовий пояс. Приклад: Континент/Столиця", color=discord.Color.from_str("#e8cb38"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        
        час = datetime.now(ZoneInfo(чистийчп)).strftime("%H:%M")
        set_guild_timezone(interaction.guild.id, чистийчп)

        embed = discord.Embed(description=f"✅ Успішно змінено часовий пояс: {чистийчп}. Зараз {час}", color=discord.Color.from_str("#3feb45"))
        await interaction.response.send_message(embed=embed, ephemeral=True)

    
    @app_commands.command(name="timezone", description="Отримайте часовий пояс на сервері")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def get_timezone(self, interaction: discord.Interaction):

        if not interaction.user.guild_permissions.administrator:
            embed = discord.Embed(description="❌ Ви немаєте прав, щоб застосовувати цю команду", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        часовий_пояс = get_guild_timezone(interaction.guild.id)
        час = datetime.now(ZoneInfo(часовий_пояс)).strftime("%H:%M")
        tembed = discord.Embed(description=f"Часовий пояс на сервері: {часовий_пояс}. Зараз: {час}", color=discord.Color.from_str("#344feb"))
        await interaction.response.send_message(embed=tembed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(timezone(bot))

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий