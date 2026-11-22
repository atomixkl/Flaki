import discord
import re
import datetime
import asyncio
from discord.ext import commands
from discord import app_commands

class moderacija(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ban", description="Видає бан користувачу")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, користувач: discord.User, причина: str | None = None, приховано: bool = False):

        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб забанити цього користувача", ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.response.send_message("Не можна банити самого себе", ephemeral=True)

        if not interaction.guild.me.guild_permissions.ban_members:
            return await interaction.response.send_message("У мене не достантьо прав, щоб видавати бан", ephemeral=True)

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None
        if людина is not None:
            if (людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner):
                return await interaction.response.send_message("Не можна банити користувача, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)
        
            if людина.top_role >= interaction.guild.me.top_role:
                return await interaction.response.send_message("Я не можу забанити цю людину, бо її роль на рівні моєї або вища", ephemeral=True)
            
            if людина == interaction.guild.owner or людина.guild_permissions.administrator:
                return await interaction.response.send_message("Я не можу видати бан власнику чи адміністратору сервера", ephemeral=True)
        
        try:
            await interaction.guild.ban(користувач, reason=причина)
            embed = discord.Embed(description=f"🔨 {користувач.mention} були забанені", color=discord.Color.from_str("#ed3326"))

            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except Exception as e:
            await interaction.response.send_message(f"Не вдалося забанити користувача: {e}", ephemeral=True)



    @app_commands.command(name="unban", description="Знімає бан з користувача")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def unban(self, interaction: discord.Interaction, id_користувача: str, приховано: bool = False):
        try:
            usrid = discord.Object(id=int(id_користувача))
            await interaction.guild.unban(usrid)

        except ValueError:
            return await interaction.response.send_message("Не правильно введений ID (повинні бути тільки цифри)", ephemeral=True)
        except discord.NotFound:
            return await interaction.response.send_message("Користувача немає в бані на цьому сервері", ephemeral=True)
        except discord.Forbidden:
            return await interaction.response.send_message("У мене немає прав, аби розбанювати учасників", ephemeral=True)
        except Exception as e:
            return await interaction.response.send_message(f"Щось пішло не так: {e}", ephemeral=True)

        embed = discord.Embed(description=f"✅ Успішно знято бан з <@{id_користувача}>", color=discord.Color.from_str("#3feb45"))
        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="fakeban", description="Фейковий бан користувача")
    async def fakeban(self, interaction: discord.Interaction, користувач: discord.Member, причина: str | None = None):
        opys = f"{користувач.mention} було забанено"
        if причина:
            opys = f"🔨 {користувач.mention} були забанені за {причина}"
        embed = discord.Embed(description=opys, color=discord.Color.from_str("#ed3326"))
        await interaction.response.send_message(embed=embed)



    @app_commands.command(name="tempban", description="Видає тимчасовий бан користувачу (не працює)")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def tempban(self, interaction: discord.Interaction, користувач: discord.User, час: str, причина: str | None = None, приховано: bool = False):

        embed = discord.Embed(description=f"🔨 {користувач.mention} отримали тимчасовий бан", color=discord.Color.from_str("#ed3326"))
        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="timeout", description="Видає таймаут користувачу")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def timeout(self, interaction: discord.Interaction, користувач: discord.User, час: str, причина: str | None = None, приховано: bool = False):

        if not interaction.user.guild_permissions.moderate_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб видати таймаут цьому користувачу", ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.response.send_message("Не можна видати таймаут самому собі", ephemeral=True)

        if not interaction.guild.me.guild_permissions.moderate_members:
            return await interaction.response.send_message("У мене не достатньо прав, щоб видавати таймаут", ephemeral=True)

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None

        if людина is None:
            return await interaction.response.send_message("Цього користувача немає на сервері", ephemeral=True)

        if людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
            return await interaction.response.send_message("Не можна видати таймаут користувачу, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)
        
        if людина.top_role >= interaction.guild.me.top_role:
            return await interaction.response.send_message("Я не можу видати таймаут користувачу, бо її роль на рівні моєї або вища", ephemeral=True)
        
        if людина == interaction.guild.owner or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу видати таймаут власнику чи адміністратору сервера", ephemeral=True)

        match = re.match(r"^(\d+)([smhdy])$", час.lower())
        if not match:
            return await interaction.response.send_message("Неправильний формат часу. Формати: 30s, 10m, 1h, 1d", ephemeral=True)

        amount, unit = match.groups()
        seconds = int(amount) * {"s": 1, "m": 60, "h": 3600, "d": 86400, "y": 31536000}[unit]

        if seconds <= 0:
            return await interaction.response.send_message("Час має бути більшим за 0", ephemeral=True)
        if seconds > 28 * 86400:
            return await interaction.response.send_message("Таймаут не може перевищувати 28 днів", ephemeral=True)

        тривалість = datetime.timedelta(seconds=seconds)

        try:
            await людина.timeout(тривалість, reason=причина)
            embed = discord.Embed(description=f"🕗 {користувач.mention} отримали таймаут", color=discord.Color.from_str("#eb8a3f"))
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except Exception as e:
            await interaction.response.send_message(f"Не вдалося видати таймаут: {e}", ephemeral=True)



    @app_commands.command(name="untimeout", description="Прибирає таймаут у користувача")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def untimeout(self, interaction: discord.Interaction, користувач: discord.Member, приховано: bool = False):

        if not interaction.user.guild_permissions.moderate_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб знімати таймаут", ephemeral=True)

        if not interaction.guild.me.guild_permissions.moderate_members:
            return await interaction.response.send_message("У мене не достатньо прав, щоб знімати таймаут", ephemeral=True)

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None

        if людина is None:
            return await interaction.response.send_message("Цього користувача немає на сервері", ephemeral=True)

        if людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
            return await interaction.response.send_message("Не можна знімати таймаут користувачу, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)
        
        if людина.top_role >= interaction.guild.me.top_role:
            return await interaction.response.send_message("Я не можу зняти таймаут користувачу, бо її роль на рівні моєї або вища", ephemeral=True)
        
        if людина == interaction.guild.owner or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу зняти таймаут власнику чи адміністратору сервера", ephemeral=True)

        if not людина.is_timed_out():
            return await interaction.response.send_message("Цей користувач не має активного таймауту", ephemeral=True)

        try:
            await людина.timeout(None)
            embed = discord.Embed(description=f"✅ Успішно знято таймаут з {людина.mention}", color=discord.Color.from_str("#3feb45"))
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except Exception as e:
            await interaction.response.send_message(f"Не вдалося зняти таймаут: {e}", ephemeral=True)
        


    @app_commands.command(name="kick", description="Викидає користувача зі сервера")
    @app_commands.guild_only()
    @app_commands.default_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, користувач: discord.User, причина: str | None = None, приховано: bool = False):

        if not interaction.user.guild_permissions.kick_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб викинути цю людину", ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.response.send_message("Не можна викинути самого себе", ephemeral=True)

        if not interaction.guild.me.guild_permissions.kick_members:
            return await interaction.response.send_message("У мене не достантьо прав, щоб викидати користувачів", ephemeral=True)

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None

        if людина is None:
            return await interaction.response.send_message("Цього користувача немає на сервері", ephemeral=True)

        if людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
                return await interaction.response.send_message("Не можна викинути користувача, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)
        
        if людина.top_role >= interaction.guild.me.top_role:
                return await interaction.response.send_message("Я не можу викинути цього користувача, бо її роль на рівні моєї або вища", ephemeral=True)
        
        if людина == interaction.guild.owner or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу викинути власника чи адміністратора сервера", ephemeral=True)

        try:
            await interaction.guild.kick(користувач, reason=причина)
            embed = discord.Embed(description=f"💨 {користувач.mention} були викинуті зі серверу", color=discord.Color.from_str("#ed3326"))
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except Exception as e:
            await interaction.response.send_message(f"Не вдалося викинути користувача: {e}", ephemeral=True)



    @app_commands.command(name="warn", description="Видає попередження користувачу")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def warn(self, interaction: discord.Interaction, користувач: discord.Member, причина: str | None = None):
        embed = discord.Embed(description=f"⚠️ {користувач.mention} отримали попередження", color=discord.Color.from_str("#ebe23f"))
        await interaction.response.send_message(embed=embed)



    @app_commands.command(name="softwarn", description="Видає попередження корситувачу")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def softwarn(self, interaction: discord.Interaction, користувач: discord.Member, причина: str | None = None):
        embed = discord.Embed(description=f"⚠️ {користувач.mention} отримали попередження", color=discord.Color.from_str("#ebe23f"))
        await interaction.response.send_message(embed=embed)


# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #ebe23f Жовтий
# #3feb45 Зелений

async def setup(bot):
    await bot.add_cog(moderacija(bot))