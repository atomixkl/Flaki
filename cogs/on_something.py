import discord
import asyncio
import datetime
from discord.ext import commands
from discord import app_commands
from jeisony import лоґ_канал, set_greetings_channel, канал_привітань

class na_shos(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="set_greetings_channel", description="Встановіть канал для привітань")
    @app_commands.describe(канал="Оберіть текстовий канал привітань")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def set_greetings_channel(self, interaction: discord.Interaction, канал: discord.TextChannel):

        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("Ви немаєте прав, щоб застосовувати цю команду", ephemeral=True)

        if interaction.guild.me:
            permissions = канал.permissions_for(interaction.guild.me)

            if not permissions.view_channel or not permissions.send_messages:
                return await interaction.response.send_message(f"У мене немає прав переглядати канал або надсилати повідомлення в {канал.mention}", ephemeral=True)
        
        set_greetings_channel(interaction.guild.id, канал.id)

        try:
            lcanal = лоґ_канал(interaction.guild)
            if lcanal:
                embed = discord.Embed(description=f"Було змінено канал для привітань на {канал.mention}", color=discord.Color.from_str("#344feb"))
                await lcanal.send(embed=embed)
        except discord.Forbidden:
                pass

        await interaction.response.send_message(f"✅ Успішно встановлено канал для привітань: {канал.mention}", ephemeral=True)


    @commands.Cog.listener()
    async def on_member_join(self, користувач: discord.Member):
        await asyncio.sleep(30)

        canal = канал_привітань(користувач.guild)
        if canal:
            try:
                await canal.send(f"Вітаємо {користувач.mention} на сервері! :3")
            except (discord.Forbidden, discord.NotFound):
                pass


    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):

        if before.content == after.content:
            return
    


    @commands.Cog.listener()
    async def on_member_ban(self, сервер: discord.Guild, користувач: discord.User):
        await asyncio.sleep(1)
        try:
            async for проходить in сервер.audit_logs(limit=3, action=discord.AuditLogAction.ban):
                if проходить.target and проходить.target.id == користувач.id:
                    break
            else:
                return

            if проходить.user and проходить.user.id == self.bot.user.id:
                return
        except discord.Forbidden:
            return

        lcanal = лоґ_канал(сервер)
        if lcanal:

            причина = проходить.reason or "Не вказано"

            if len(причина) > 1024:
                причина = причина[:1021] + "..."

            модератор = проходить.user.mention if проходить.user else "Невідомо"

            lembed = discord.Embed(title="Бан", description=f"🔨 Було забанено <@{користувач.id}>", color=discord.Color.from_str("#ed3326"))
            lembed.add_field(name="Модератор", value=модератор, inline=True)
            lembed.add_field(name="Причина", value=причина, inline=False)
            lembed.set_thumbnail(url=користувач.display_avatar.url)
            lembed.set_footer(text=сервер.name)

            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass



    @commands.Cog.listener()
    async def on_member_remove(self, користувач: discord.Member):

        сервер = користувач.guild

        await asyncio.sleep(1)

        ліміт = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=10)   
        
        try:
            async for проходить in сервер.audit_logs(limit=3, action=discord.AuditLogAction.kick):
                if проходить.target and проходить.target.id == користувач.id and проходить.created_at >= ліміт:
                    if проходить.user and проходить.user.id == self.bot.user.id:
                        return

                    lcanal = лоґ_канал(сервер)
                    if lcanal:
                        причина = проходить.reason or "Не вказано"
                        if len(причина) > 1024:
                            причина = причина[:1021] + "..."

                        час_футер = datetime.datetime.now(datetime.timezone.utc)    

                        модератор = проходить.user.mention if проходить.user else "Невідомо"

                        lembed = discord.Embed(title=f"{користувач} були викинуті зі серверу", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
                        lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
                        lembed.add_field(name="Модератор", value=модератор, inline=True)
                        lembed.add_field(name="Причина", value=причина, inline=False)
                        lembed.set_thumbnail(url=користувач.display_avatar.url)
                        lembed.set_footer(text=сервер.name)

                        try:
                            await lcanal.send(embed=lembed)
                        except discord.Forbidden:
                            pass
                    return

            async for бан in сервер.audit_logs(limit=3, action=discord.AuditLogAction.ban):
                if бан.target and бан.target.id == користувач.id and бан.created_at >= ліміт:
                    return

        except discord.Forbidden:
            return

        lcanal = лоґ_канал(сервер)
        if lcanal:
            
            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title=f"{користувач} покинули сервер", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
            lembed.set_thumbnail(url=користувач.display_avatar.url)
            lembed.set_footer(text=сервер.name)

            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass


    @commands.Cog.listener()
    async def on_member_update(self, до: discord.Member, після: discord.Member):

        if до.timed_out_until == після.timed_out_until:
            return
        if після.timed_out_until is None:
            return

        сервер = після.guild
        await asyncio.sleep(1)

        try:
            async for проходить in сервер.audit_logs(limit=3, action=discord.AuditLogAction.member_update):
                if проходить.target and проходить.target.id == після.id:
                    break
            else:
                return

            if проходить.user and проходить.user.id == self.bot.user.id:
                return
        except discord.Forbidden:
            return

        lcanal = лоґ_канал(сервер)
        if lcanal:

            причина = проходить.reason or "Не вказано"

            if len(причина) > 1024:
                причина = причина[:1021] + "..."

            модератор = проходить.user.mention if проходить.user else "Невідомо"
        
            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            lembed = discord.Embed(title=f"{після} отримали таймаут", color=discord.Color.from_str("#eb8a3f"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{після.id}>", inline=True)
            lembed.add_field(name="Модератор", value=модератор, inline=True)
            lembed.add_field(name="Закінчується", value=f"<t:{int(після.timed_out_until.timestamp())}:R>", inline=True)
            lembed.add_field(name="Причина", value=причина, inline=False)
            lembed.set_thumbnail(url=після.display_avatar.url)
            lembed.set_footer(text=сервер.name)

            try:
                await lcanal.send(embed=lembed)
            except discord.Forbidden:
                pass


async def setup(bot):
    await bot.add_cog(na_shos(bot))