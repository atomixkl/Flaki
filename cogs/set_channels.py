import discord
import datetime
from discord.ext import commands
from discord import app_commands
from jeisony import set_greetings_channel, канал_привітань, set_guild_log_channel_id, set_report_channel, get_report_channel, лоґ_канал
from jeisony import канал_днів_народження, set_birthdays_channel, get_guild_timezone, get_guild_log_channel_id

class set_channels(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="set_channel", description="Встановіть потрібні канали для бота")
    @app_commands.describe(тип="Оберіть тип каналу, який встановити", канал="Оберіть канал, куди будуть надходити повідомлення")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    @app_commands.choices(тип=[
        app_commands.Choice(name="Дні народження", value="birthdays"),
        app_commands.Choice(name="Вітання нових учасників", value="greetings"),
        app_commands.Choice(name="Скарги від учасників", value="reports"),
        app_commands.Choice(name="Лоґи модерації та подій", value="logs")
    ])
    async def set_channel(self, interaction: discord.Interaction, тип: app_commands.Choice[str], канал: discord.TextChannel | None = None):

        if not interaction.user.guild_permissions.administrator:
            embed = discord.Embed(description="❌ У вас немає прав, щоб використовувати цю команду", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        
        if канал:
            if interaction.guild.me:
                permissions = канал.permissions_for(interaction.guild.me)
                if not permissions.view_channel or not permissions.send_messages:
                    embed = discord.Embed(description=f"❌ У мене немає прав переглядати канал або надсилати повідомлення в {канал.mention}",
                    color=discord.Color.from_str("#ed3326"))
                    return await interaction.response.send_message(embed=embed, ephemeral=True)

        час_футер = datetime.datetime.now(datetime.timezone.utc)    
        canal_id = канал.id if канал else None

        if тип.value == "logs":
            if канал:
                everyonecanal = канал.permissions_for(interaction.guild.default_role)
                if everyonecanal.view_channel:
                    embed = discord.Embed(description="⚠️ Цей канал відкритий для @everyone. Оберіть приватний канал тільки для модераторів",
                    color=discord.Color.from_str("#e8cb38"))
                    return await interaction.response.send_message(embed=embed, ephemeral=True)
                
            set_guild_log_channel_id(interaction.guild.id, canal_id)

            log_canal = get_guild_log_channel_id(interaction.guild.id)
            lcanal = interaction.guild.get_channel(log_canal) if log_canal else None

            if канал:
                if isinstance(lcanal, discord.TextChannel):
                    embed = discord.Embed(title=f"📒 Було змінено канал для лоґів", color=discord.Color.from_str("#e8cb38"), timestamp=час_футер)
                    embed.add_field(name="Канал", value=lcanal.mention)
                    embed.add_field(name="Модератор", value=interaction.user.mention)
                    embed.set_footer(text=f"{interaction.guild.name}")
                    try:
                        await lcanal.send(embed=embed)
                    except discord.Forbidden:
                        pass

        elif тип.value == "greetings":        
            set_greetings_channel(interaction.guild.id, canal_id)

            if канал:
                try:
                    lcanal = лоґ_канал(interaction.guild)
                    if lcanal:
                        embed = discord.Embed(title=f"📒 Було змінено канал для привітань", color=discord.Color.from_str("#e8cb38"), timestamp=час_футер)
                        embed.add_field(name="Канал", value=канал.mention)
                        embed.add_field(name="Модератор", value=interaction.user.mention)
                        embed.set_footer(text=f"{interaction.guild.name}")
                        await lcanal.send(embed=embed)
                except discord.Forbidden:
                    pass

        elif тип.value == "reports":
            set_report_channel(interaction.guild.id, canal_id)  

            if канал:
                try:
                    lcanal = лоґ_канал(interaction.guild)
                    if lcanal:
                        embed = discord.Embed(title=f"📒 Було змінено канал для скарг", color=discord.Color.from_str("#e8cb38"), timestamp=час_футер)
                        embed.add_field(name="Канал", value=канал.mention)
                        embed.add_field(name="Модератор", value=interaction.user.mention)
                        embed.set_footer(text=f"{interaction.guild.name}")
                        await lcanal.send(embed=embed)
                except discord.Forbidden:
                    pass 

        elif тип.value == "birthdays":        
            set_birthdays_channel(interaction.guild.id, canal_id)

            if канал:
                try:
                    lcanal = лоґ_канал(interaction.guild)
                    if lcanal:
                        embed = discord.Embed(title=f"📒 Було змінено канал для днів народжень", color=discord.Color.from_str("#e8cb38"), timestamp=час_футер)
                        embed.add_field(name="Канал", value=канал.mention)
                        embed.add_field(name="Модератор", value=interaction.user.mention)
                        embed.set_footer(text=f"{interaction.guild.name}")
                        await lcanal.send(embed=embed)
                except discord.Forbidden:
                    pass

        if канал:
            sembed = discord.Embed(description=f"✅ Успішно встановлено канал для {тип.name.lower()}", color=discord.Color.from_str("#3feb45"))
            sembed.add_field(name="Канал", value=канал.mention)
            await interaction.response.send_message(embed=sembed, ephemeral=True)
        
        else:
            sembed = discord.Embed(description=f"✅ Успішно прибрано канал для {тип.name.lower()}", color=discord.Color.from_str("#3feb45"))
            await interaction.response.send_message(embed=sembed, ephemeral=True)
            try:
                lcanal = лоґ_канал(interaction.guild)
                if lcanal:
                    embed = discord.Embed(title=f"📒 Було прибрано канал для {тип.name.lower()}", color=discord.Color.from_str("#e8cb38"), timestamp=час_футер)
                    embed.add_field(name="Модератор", value=interaction.user.mention)
                    embed.set_footer(text=f"{interaction.guild.name}")
                    await lcanal.send(embed=embed)
            except discord.Forbidden:
                pass

async def setup(bot):
    await bot.add_cog(set_channels(bot))

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий