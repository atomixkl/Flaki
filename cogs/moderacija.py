import discord
import re
import datetime
import time
from discord.ext import commands, tasks
from discord import app_commands
from jeisony import add_warn, clear_warns, get_user_warns, get_guild_warns, add_tempban, remove_tempban, get_due_tempbans
from jeisony import get_guild_tempbans, лоґ_канал

class storinky(discord.ui.View):
    def __init__(self, сторінки: list[str], title, сервер):
        super().__init__(timeout=600)
        self.сторінки = сторінки
        self.title = title
        self.сервер = сервер
        self.index = 0

    def plusembed(self):
        return discord.Embed(title=self.title, description=self.сторінки[self.index],
        color=discord.Color.from_str("#3feb45")).set_footer(text=f"{self.сервер} • Сторінка {self.index + 1}/{len(self.сторінки)}")

    @discord.ui.button(label="◀", style=discord.ButtonStyle.secondary)
    async def nazad(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.index = (self.index - 1) % len(self.сторінки)
        await interaction.response.edit_message(embed=self.plusembed(), view=self)

    @discord.ui.button(label="▶", style=discord.ButtonStyle.secondary)
    async def vpered(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.index = (self.index + 1) % len(self.сторінки)
        await interaction.response.edit_message(embed=self.plusembed(), view=self)



class moderacija(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.tempban_watcher.start()

    async def cog_unload(self):
        self.tempban_watcher.cancel()


    @tasks.loop(seconds=30)
    async def tempban_watcher(self):
        now_ts = time.time()
        for guild_id, user_id, _info in get_due_tempbans(now_ts):
            guild = self.bot.get_guild(guild_id)
            if guild is None:
                continue
            try:
                await guild.unban(discord.Object(id=user_id), reason="Тимчасовий бан закінчився")
            except discord.NotFound:
                print(f"Користувач {user_id} вже не перебуває в бані на сервері {guild_id}")
            except (discord.Forbidden, discord.HTTPException):
                continue    
            remove_tempban(guild_id, user_id)


    @tempban_watcher.before_loop
    async def before_tempban_watcher(self):
        await self.bot.wait_until_ready()



    @app_commands.command(name="ban", description="Видає бан користувачу")
    @app_commands.describe(користувач="Кого банити", причина="Вкажіть через що бан", приховано="Можете застосувати команду приватно")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, користувач: discord.User, причина: str | None = None, приховано: bool = False):

        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб забанити цього користувача", ephemeral=True)
        
        if користувач.id == interaction.guild.owner_id:
            return await interaction.response.send_message("Я не можу видати бан власнику сервера", ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.response.send_message("Не можна банити самого себе", ephemeral=True)

        if not interaction.guild.me.guild_permissions.ban_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб видавати бан", ephemeral=True)

        людина = interaction.guild.get_member(користувач.id)
        if людина is not None:
            if людина.guild_permissions.administrator:
                return await interaction.response.send_message("Я не можу видати бан адміністратору сервера", ephemeral=True)

            if (людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner):
                return await interaction.response.send_message("Не можна банити користувача, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)
        
            if людина.top_role >= interaction.guild.me.top_role:
                return await interaction.response.send_message("Я не можу забанити цю людину, бо її роль на рівні моєї або вища", ephemeral=True)  

        причина = причина or "Не вказано"
        try:
            await interaction.guild.ban(користувач, reason=f"Видав {interaction.user} (ID: {interaction.user.id}) за {причина}"[:512])

            remove_tempban(interaction.guild.id, користувач.id)

        except discord.Forbidden:
            return await interaction.response.send_message("Недостатньо прав для видачі бану", ephemeral=True)
        except discord.HTTPException:
            return await interaction.response.send_message("Не вдалося забанити користувача", ephemeral=True)
        
        lcanal = лоґ_канал(interaction.guild)
        if lcanal:

            if len(причина) > 1024:
                причина = причина[:1021] + "..."

            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title=f"{користувач} отримали бан", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
            lembed.add_field(name="Модератор", value=interaction.user.mention, inline=True)
            lembed.add_field(name="Причина", value=причина, inline=False)
            lembed.set_thumbnail(url=користувач.display_avatar.url)
            lembed.set_footer(text=f"{interaction.guild.name}")

            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass
        
        embed = discord.Embed(description=f"🔨 {користувач.mention} були забанені", color=discord.Color.from_str("#ed3326"))
        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="unban", description="Знімає бан з користувача")
    @app_commands.describe(id_користувача="Вкажіть саме Діскорд ID забаненого акаунту", приховано="Можете застосувати команду приватно")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def unban(self, interaction: discord.Interaction, id_користувача: str, приховано: bool = False):

        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб прибирати бани", ephemeral=True)

        if not interaction.guild.me.guild_permissions.ban_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб прибирати бан", ephemeral=True)

        try:
            usrid = discord.Object(id=int(id_користувача))
            await interaction.guild.unban(usrid, reason=f"Зняв {interaction.user} (ID: {interaction.user.id})")

        except ValueError:
            return await interaction.response.send_message("Неправильно введений ID (повинні бути тільки цифри)", ephemeral=True)
        except discord.NotFound:
            return await interaction.response.send_message("Користувача немає в бані на цьому сервері", ephemeral=True)
        except discord.Forbidden:
            return await interaction.response.send_message("У мене немає прав, аби розбанювати учасників", ephemeral=True)
        except discord.HTTPException:
            return await interaction.response.send_message("Щось пішло не так", ephemeral=True)

        remove_tempban(interaction.guild.id, usrid.id)

        embed = discord.Embed(description=f"✅ Успішно знято бан з <@{usrid.id}>", color=discord.Color.from_str("#3feb45"))
        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="fakeban", description="Фейковий бан користувача")
    @app_commands.describe(користувач="Кого фейково банити", причина="Вкажіть через що")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def fakeban(self, interaction: discord.Interaction, користувач: discord.Member, причина: str | None = None):

        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб виконати цю команду", ephemeral=True)

        opys = f"🔨 {користувач.mention} були забанені"
        if причина:
            opys = f"🔨 {користувач.mention} були забанені за {причина}"[:4096]
        embed = discord.Embed(description=opys, color=discord.Color.from_str("#ed3326"))
        await interaction.response.send_message(embed=embed)



    @app_commands.command(name="tempban", description="Видає тимчасовий бан користувачу")
    @app_commands.describe(користувач="Кого банити", час="На скільки тимчасово забанити", причина="Вкажіть через що бан", приховано="Можете застосувати команду приватно")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def tempban(self, interaction: discord.Interaction, користувач: discord.User, час: str, причина: str | None = None, приховано: bool = False):

        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб забанити цього користувача", ephemeral=True)
        
        if користувач.id == interaction.guild.owner_id:
            return await interaction.response.send_message("Я не можу видати бан власнику сервера", ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.response.send_message("Не можна банити самого себе", ephemeral=True)

        if not interaction.guild.me.guild_permissions.ban_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб видавати бан", ephemeral=True)

        людина = interaction.guild.get_member(користувач.id)
        if людина is not None:
            if людина.guild_permissions.administrator:
                return await interaction.response.send_message("Я не можу видати бан адміністратору сервера", ephemeral=True)

            if (людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner):
                return await interaction.response.send_message("Не можна банити користувача, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)
        
            if людина.top_role >= interaction.guild.me.top_role:
                return await interaction.response.send_message( "Я не можу забанити цю людину, бо її роль на рівні моєї або вища", ephemeral=True)      

        match = re.match(r"^(\d+)([smhdy])$", час.lower())
        if not match:
            return await interaction.response.send_message("Неправильний формат часу. Формати: 30s, 40m, 12h, 30d, 1y", ephemeral=True)

        amount, unit = match.groups()
        seconds = int(amount) * {"s": 1, "m": 60, "h": 3600, "d": 86400, "y": 31536000}[unit]

        if seconds <= 0:
            return await interaction.response.send_message("Час має бути більшим за 0", ephemeral=True)
        if seconds > 1825 * 86400:
            return await interaction.response.send_message("Тимчасовий бан не може перевищувати 5 років", ephemeral=True)

        причина = причина or "Не вказана" 

        expires_at = time.time() + seconds

        try:
            await interaction.guild.ban(користувач, reason=f"Видав {interaction.user} (ID: {interaction.user.id}) за {причина}"[:512])
        except discord.Forbidden:
            return await interaction.response.send_message("Недостатньо прав для видачі бану", ephemeral=True)
        except discord.HTTPException:
            return await interaction.response.send_message("Не вдалося забанити користувача", ephemeral=True)

        add_tempban(guild_id=interaction.guild.id, user_id=користувач.id, expires_at=expires_at, reason=причина, moderator_id=interaction.user.id,
        user_name=користувач.name, moderator_name=interaction.user.name)

        lcanal = лоґ_канал(interaction.guild)
        if lcanal:

            if len(причина) > 1024:
                причина = причина[:1021] + "..."
            
            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title=f"{користувач} отримали тимчасовий бан", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
            lembed.add_field(name="Модератор", value=interaction.user.mention, inline=True)
            lembed.add_field(name="Закінчується", value=f"<t:{int(expires_at)}:R>", inline=False)
            lembed.add_field(name="Причина", value=причина, inline=False)
            lembed.set_thumbnail(url=користувач.display_avatar.url)
            lembed.set_footer(text=f"{interaction.guild.name}")


            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass

        embed = discord.Embed(description=f"🔨 {користувач.mention} отримали тимчасовий бан", color=discord.Color.from_str("#ed3326"))
        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="tempbanlist", description="Показує список тимчасових банів")
    @app_commands.guild_only()
    @app_commands.default_permissions(ban_members=True)
    async def tempbanlist(self, interaction: discord.Interaction):

        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб переглядати цей список", ephemeral=True)

        active_bans = get_guild_tempbans(interaction.guild.id)
        if not active_bans:
            return await interaction.response.send_message("На цьому сервері немає активних тимчасових банів", ephemeral=True)

        рядки = []
        for idx, (uid_str, entries) in enumerate(active_bans.items(), start=1):
            if not entries:
                continue
            try:
                expires_ts = int(float(entries.get("expires_at", 0)))
            except ValueError:
                expires_ts = 0
            except TypeError:
                expires_ts = 0

            причина = entries.get("reason") or "Не вказана"
            if len(причина) > 300:
                причина = причина[:300] + "..."

            if uid_str:
                user_khto = f"<@{uid_str}>"
            else:
                user_khto = entries.get("user_name") or "Невідомо"


            mod_id = entries.get("moderator_id")

            if mod_id:
                mod_khto = f"<@{mod_id}>"
            else:
                mod_khto = entries.get("moderator_name") or "Невідомо"

            закінчується = f"<t:{expires_ts}:f>" if expires_ts > 0 else "Невідомо" 

            рядки.append(
                f"**{idx}.** Користувач: {user_khto}\n"
                f"Модератор: {mod_khto}\n"
                f"Закінчується: {закінчується}\n"
                f"Причина: {причина}\n")
                
        try:
            сторінки = ["\n".join(рядки[i:i + 3]) for i in range(0, len(рядки), 3)]
            view = storinky(сторінки, f"Активні тимчасові бани на сервері ({len(active_bans)})", сервер=interaction.guild.name)

            await interaction.response.send_message(embed=view.plusembed(), view=view, ephemeral=True)

        except discord.HTTPException:
            if not interaction.response.is_done():
                return await interaction.response.send_message("Щось пішло не так", ephemeral=True)



    @app_commands.command(name="timeout", description="Видає таймаут користувачу")
    @app_commands.describe(користувач="Кому дати таймаут", час="На скільки таймаут", причина="Вкажіть через що таймаут", приховано="Можете застосувати команду приватно")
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
        
        if людина.id == interaction.guild.owner_id or людина.guild_permissions.administrator:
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
        expires_at = time.time() + seconds
        причина = причина or "Не вказано"

        try:
            await людина.timeout(тривалість, reason=f"Видав {interaction.user} (ID: {interaction.user.id}) за {причина}"[:512])
            embed = discord.Embed(description=f"🕗 {користувач.mention} отримали таймаут", color=discord.Color.from_str("#eb8a3f"))
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except discord.Forbidden:
            return await interaction.response.send_message("Недостатньо прав, щоб видати таймаут", ephemeral=True)
        except discord.HTTPException:
            return await interaction.response.send_message("Не вдалося видати таймаут", ephemeral=True)
        
        lcanal = лоґ_канал(interaction.guild)
        if lcanal:

            if len(причина) > 1024:
                причина = причина[:1021] + "..."

            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title=f"{користувач} отримали таймаут", color=discord.Color.from_str("#eb8a3f"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
            lembed.add_field(name="Модератор", value=interaction.user.mention, inline=True)
            lembed.add_field(name="Закінчується", value=f"<t:{int(expires_at)}:R>", inline=False)
            lembed.add_field(name="Причина", value=причина, inline=False)
            lembed.set_thumbnail(url=користувач.display_avatar.url)
            lembed.set_footer(text=f"{interaction.guild.name}")


            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass



    @app_commands.command(name="untimeout", description="Прибирає таймаут у користувача")
    @app_commands.describe(користувач="Кому зняти таймаут", приховано="Можете застосувати команду приватно")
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
        
        if людина.id == interaction.guild.owner_id or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу зняти таймаут власнику чи адміністратору сервера", ephemeral=True)

        if not людина.is_timed_out():
            return await interaction.response.send_message("Цей користувач не має активного таймауту", ephemeral=True)

        try:
            await людина.timeout(None, reason=f"Зняв {interaction.user} (ID: {interaction.user.id})")
            embed = discord.Embed(description=f"✅ Успішно знято таймаут з {людина.mention}", color=discord.Color.from_str("#3feb45"))
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except discord.HTTPException:
            return await interaction.response.send_message("Не вдалося зняти таймаут", ephemeral=True)
        


    @app_commands.command(name="kick", description="Викидає користувача зі сервера")
    @app_commands.describe(користувач="Кого викинути зі сервера", причина="Вкажіть через що кік", приховано="Можете застосувати команду приватно")
    @app_commands.guild_only()
    @app_commands.default_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, користувач: discord.User, причина: str | None = None, приховано: bool = False):

        if not interaction.user.guild_permissions.kick_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб викинути цю людину", ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.response.send_message("Не можна викинути самого себе", ephemeral=True)

        if not interaction.guild.me.guild_permissions.kick_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб викидати користувачів", ephemeral=True)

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
        
        if людина.id == interaction.guild.owner_id or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу викинути власника чи адміністратора сервера", ephemeral=True)

        причина = причина or "Не вказано"
        
        try:
            await interaction.guild.kick(користувач, reason=f"Видав {interaction.user} (ID: {interaction.user.id}) за {причина}"[:512])
            embed = discord.Embed(description=f"💨 {користувач.mention} були викинуті зі серверу", color=discord.Color.from_str("#ed3326"))
            await interaction.response.send_message(embed=embed, ephemeral=приховано)

        except discord.Forbidden:
            return await interaction.response.send_message("Недостатньо прав, щоб викинути користувача", ephemeral=True)
        except discord.HTTPException:
            return await interaction.response.send_message("Не вдалося викинути користувача", ephemeral=True)
        
        lcanal = лоґ_канал(interaction.guild)
        if lcanal:

            if len(причина) > 1024:
                причина = причина[:1021] + "..."

            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title=f"{користувач} були викинуті зі серверу", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
            lembed.add_field(name="Модератор", value=interaction.user.mention, inline=True)
            lembed.add_field(name="Причина", value=причина, inline=False)
            lembed.set_thumbnail(url=користувач.display_avatar.url)
            lembed.set_footer(text=f"{interaction.guild.name}")


            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass



    @app_commands.command(name="purge", description="Масово видаляє певну кількість повідомлень")
    @app_commands.describe(кількість_повідомлень="Скільки видалити повідомлень у цьому каналі", приховано="Можете застосувати команду приватно")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def purge(self, interaction: discord.Interaction, кількість_повідомлень: int, приховано: bool = False):

        await interaction.response.defer(ephemeral=True)

        if not interaction.user.guild_permissions.administrator:
            return await interaction.followup.send("Ви не маєте прав, щоб масово видаляти повідомлення", ephemeral=True)

        if not interaction.guild.me.guild_permissions.manage_messages:
            return await interaction.followup.send("У мене недостатньо прав, щоб масово видаляти повідомлення", ephemeral=True)

        if кількість_повідомлень < 1 or кількість_повідомлень > 100:
            return await interaction.followup.send("За раз можна видалити від 1 до 100 повідомлень", ephemeral=True)     

        canal = interaction.channel

        if canal is None or not hasattr(canal, "purge"):
            return await interaction.followup.send("На цьому каналі неможливо видаляти повідомлення", ephemeral=True) 
        
        try:
            видалено = await canal.purge(limit=кількість_повідомлень)
        except discord.Forbidden:
            return await interaction.followup.send("Недостатньо прав, щоб видалити повідомлення в цьому каналі", ephemeral=True)
        except discord.HTTPException:
            return await interaction.followup.send("Не вдалося видалити повідомлення", ephemeral=True)

        embed = discord.Embed(description=f"🗑️ Успішно видалено повідомлень: {len(видалено)}", color=discord.Color.from_str("#3feb45"))
        await interaction.followup.send(embed=embed, ephemeral=приховано)

        
        lcanal = лоґ_канал(interaction.guild)
        if lcanal:

            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title="Масове видалення повідомлень", description=f"Успішно видалено {len(видалено)} повідомлень в {canal.mention}",
            color=discord.Color.from_str("#3feb45"), timestamp=час_футер)
            lembed.add_field(name="Модератор", value=interaction.user.mention, inline=True)
            lembed.set_footer(text=f"{interaction.guild.name}")

            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass   





    @app_commands.command(name="warn", description="Видає попередження користувачу")
    @app_commands.describe(користувач="Кому дати варн", причина="Вкажіть через що варн")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def warn(self, interaction: discord.Interaction, користувач: discord.User, причина: str | None = None):

        if not interaction.user.guild_permissions.moderate_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб видавати варни", ephemeral=True)

        if not interaction.guild.me.guild_permissions.moderate_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб видавати варни", ephemeral=True) 

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None

        if людина is None:
            return await interaction.response.send_message("Цього користувача немає на сервері", ephemeral=True)

        if людина.top_role >= interaction.guild.me.top_role:
            return await interaction.response.send_message("Я не можу дати варн цій людині, бо її роль на рівні моєї або вища", ephemeral=True) 

        if людина.id == interaction.guild.owner_id or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу видати варн власнику чи адміністратору сервера", ephemeral=True)

        if людина.id == interaction.user.id:
            return await interaction.response.send_message("Не можна видавати варн самому собі", ephemeral=True)

        if людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
            return await interaction.response.send_message("Не можна видати варн користувачу, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)

        if людина.bot:
            return await interaction.response.send_message("Не можна видавати варн боту", ephemeral=True)

        причина = причина or "Не вказана"
        тривалість = datetime.timedelta(hours=6)

        поточні_варни = len(get_user_warns(interaction.guild.id, людина.id))
        warns_c = поточні_варни + 1
        max_warns = 3

        expires_at = time.time() + тривалість.total_seconds()

        if warns_c >= max_warns:
            try:
                await людина.timeout(тривалість, reason=f"Видав {interaction.user} (ID: {interaction.user.id}) за {причина}"[:512])
            except discord.Forbidden:
                return await interaction.response.send_message("Недостатньо прав, щоб видати таймаут", ephemeral=True)
            except discord.HTTPException:
                return await interaction.response.send_message("Не вдалося видати таймаут", ephemeral=True)

            clear_warns(guild_id=interaction.guild.id, user_id=людина.id)
            embed = discord.Embed(description=f"🕗 {людина.mention} отримали таймаут. Варнів: **{warns_c}/{max_warns}**", color=discord.Color.from_str("#eb8a3f"))

            lcanal = лоґ_канал(interaction.guild)
            if lcanal:

                if len(причина) > 1024:
                    причина = причина[:1021] + "..."

                час_футер = datetime.datetime.now(datetime.timezone.utc)    

                lembed = discord.Embed(title=f"{користувач} отримали таймаут", color=discord.Color.from_str("#eb8a3f"), timestamp=час_футер)
                lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
                lembed.add_field(name="Модератор", value=interaction.user.mention, inline=True)
                lembed.add_field(name="Закінчується", value=f"<t:{int(expires_at)}:R>", inline=False)
                lembed.add_field(name="Причина", value=f"За перевищення варнів: {причина}", inline=False)
                lembed.set_thumbnail(url=користувач.display_avatar.url)
                lembed.set_footer(text=f"{interaction.guild.name}")


                try:
                    await lcanal.send(embed=lembed)
                except discord.Forbidden:
                    pass
        else:
            add_warn(guild_id=interaction.guild.id, user_id=людина.id, reason=причина, moderator_id=interaction.user.id, 
            user_name=людина.name, moderator_name=interaction.user.name)

            embed = discord.Embed(description=f"⚠️ {людина.mention} отримали попередження **{warns_c}/{max_warns}**", color=discord.Color.from_str("#ebe23f"))

        await interaction.response.send_message(embed=embed)



    @app_commands.command(name="warnsclear", description="Прибирає всі попередження у користувача")
    @app_commands.describe(користувач="У кого зняти варни", приховано="Можете застосувати команду приватно")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def clwarn(self, interaction: discord.Interaction, користувач: discord.User, приховано: bool = False):

        if not interaction.user.guild_permissions.moderate_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб прибирати варни", ephemeral=True)

        if not interaction.guild.me.guild_permissions.moderate_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб прибирати варни", ephemeral=True)

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None

        if людина is None:
            return await interaction.response.send_message("Цього користувача немає на сервері", ephemeral=True)

        if людина.id == interaction.guild.owner_id or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Власник чи адміністратор сервера не мають варнів", ephemeral=True)

        if людина.bot:
            return await interaction.response.send_message("Боти не мають варнів", ephemeral=True)

        if людина.id == interaction.user.id:
            return await interaction.response.send_message("Не можна прибирати варн самому собі", ephemeral=True)


        current_warns = get_user_warns(interaction.guild.id, людина.id)
        if not current_warns:
            return await interaction.response.send_message("У цього користувача немає попереджень на цьому сервері", ephemeral=True)

        clear_warns(interaction.guild.id, людина.id)

        embed = discord.Embed(description=f"✅ Успішно прибрано варни у {людина.mention}", color=discord.Color.from_str("#3feb45"))

        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="warnlist", description="Показує список варнів")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def warnlist(self, interaction: discord.Interaction):

        if not interaction.user.guild_permissions.moderate_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб переглядати цей список", ephemeral=True)

        guild_warns = get_guild_warns(interaction.guild.id)
        max_warns = 3

        if not guild_warns:
            return await interaction.response.send_message("На цьому сервері немає користувачів з активними варнами", ephemeral=True)

        рядки = []
        for idx, (uid_str, entries) in enumerate(guild_warns.items(), start=1):
            if not entries:
                continue
            кількість = len(entries)
            останній = entries[-1]
            остання_причина = останній.get("reason") or "Не вказана"
            if len(остання_причина) > 300:
                остання_причина = остання_причина[:300] + "..."


            if uid_str:
                user_khto = f"<@{uid_str}>"
            else:
                user_khto = останній.get("user_name") or "Невідомо"

            mod_id = останній.get("moderator_id")

            if mod_id:
                mod_khto = f"<@{mod_id}>"
            else:
                mod_khto = останній.get("moderator_name") or "Невідомо"

            рядки.append(f"**{idx}.** Користувач: {user_khto}\n"
                f"Модератор: {mod_khto}\n"
                f"Варнів: **{кількість}/{max_warns}**\n"
                f"Остання причина: {остання_причина}\n")

        try:
            сторінки = ["\n".join(рядки[i:i + 5]) for i in range(0, len(рядки), 5)]
            view = storinky(сторінки, f"Активні варни на сервері ({len(guild_warns)})", сервер=interaction.guild.name)

            await interaction.response.send_message(embed=view.plusembed(), view=view, ephemeral=True)

        except discord.HTTPException:
            if not interaction.response.is_done():
                return await interaction.response.send_message("Щось пішло не так", ephemeral=True)



    @app_commands.command(name="softwarn", description="Видає попередження користувачу")
    @app_commands.describe(користувач="Кому дати варн", причина="Вкажіть через що варн")
    @app_commands.guild_only()
    @app_commands.default_permissions(moderate_members=True)
    async def softwarn(self, interaction: discord.Interaction, користувач: discord.Member, причина: str | None = None):

        if not interaction.user.guild_permissions.moderate_members:
            return await interaction.response.send_message("Ви не маєте прав, щоб видавати варни", ephemeral=True)

        if not interaction.guild.me.guild_permissions.moderate_members:
            return await interaction.response.send_message("У мене недостатньо прав, щоб видавати варни", ephemeral=True) 

        try:
            людина = interaction.guild.get_member(користувач.id) or await interaction.guild.fetch_member(користувач.id)
        except discord.NotFound:
            людина = None

        if людина is None:
            return await interaction.response.send_message("Цього користувача немає на сервері", ephemeral=True)

        if людина.top_role >= interaction.guild.me.top_role:
            return await interaction.response.send_message("Я не можу дати варн цій людині, бо її роль на рівні моєї або вища", ephemeral=True) 

        if людина.id == interaction.guild.owner_id or людина.guild_permissions.administrator:
            return await interaction.response.send_message("Я не можу видати варн власнику чи адміністратору сервера", ephemeral=True)

        if людина.id == interaction.user.id:
            return await interaction.response.send_message("Не можна видавати варн самому собі", ephemeral=True)

        if людина.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
            return await interaction.response.send_message("Не можна видати варн користувачу, що має роль на тому ж рівні або вище ніж у вас", ephemeral=True)

        if людина.bot:
            return await interaction.response.send_message("Не можна видавати варн боту", ephemeral=True)

        embed = discord.Embed(description=f"⚠️ {користувач.mention} отримали попередження", color=discord.Color.from_str("#ebe23f"))
        await interaction.response.send_message(embed=embed)


# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #ebe23f Жовтий
# #3feb45 Зелений

async def setup(bot):
    await bot.add_cog(moderacija(bot))