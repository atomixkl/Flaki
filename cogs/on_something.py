import discord
import asyncio
import datetime
from discord.ext import commands
from discord import app_commands
from jeisony import лоґ_канал, set_greetings_channel, канал_привітань, remove_user_birthday, update_user_activity

class na_shos(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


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
    async def on_message(self, message: discord.Message):
        if message.author.bot or message.guild is None:
            return

        now_ts = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
        update_user_activity(message.guild.id, message.author.id, now_ts)


    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):

        if before.content == after.content:
            return
        
        if after.author.bot:
            return
        
        if not after.guild:
            return

        lcanal = лоґ_канал(after.guild)
    
        сервер = after.guild

        if not isinstance(lcanal, discord.TextChannel):
            return

        if after.channel.id == lcanal.id:
            return
        
        if after.guild.me:
                permissions = lcanal.permissions_for(сервер.me)

                if not permissions.view_channel or not permissions.send_messages:
                    return

        bcontent = before.content if before.content else "Порожньо"
        if len(bcontent) > 1024:
            bcontent = bcontent[:1021] + "..."

        acontent = after.content if after.content else "Порожньо"
        if len(acontent) > 1024:
            acontent = acontent[:1021] + "..."

        if lcanal:

            час_футер = datetime.datetime.now(datetime.timezone.utc)    

            embed = discord.Embed(description=f"**📝 Було змінено повідомлення в {after.channel.mention} від {after.author.mention}**", color=discord.Color.from_str("#344feb"), timestamp=час_футер)
            embed.add_field(name="Cтаре повідомлення", value=bcontent, inline=False)
            embed.add_field(name="Нове повідомлення", value=acontent, inline=False)
            embed.set_author(name=after.author.display_name, icon_url=after.author.display_avatar.url)
            embed.set_footer(text=сервер.name)

            try:
                await lcanal.send(embed=embed)
            except discord.Forbidden:
                pass


    @commands.Cog.listener()
    async def on_member_ban(self, сервер: discord.Guild, користувач: discord.User):
        await asyncio.sleep(1)
        ліміт = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=10)   


        try:
            async for проходить in сервер.audit_logs(limit=3, action=discord.AuditLogAction.ban):
                if проходить.target and проходить.target.id == користувач.id and проходить.created_at >= ліміт:
                    if проходить.user and проходить.user.id == self.bot.user.id:
                        return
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


            if користувач.joined_at:
                kjoined = int(користувач.joined_at.timestamp())
                kjoinedt = f"<t:{kjoined}:f> (<t:{kjoined}:R>)"
            else:
                kjoinedt = "Невідомо"

            lembed = discord.Embed(title="Бан", description=f"Було забанено <@{користувач.id}>", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
            lembed.add_field(name="Модератор", value=модератор, inline=True)
            lembed.add_field(name="Дата приєднання", value=kjoinedt, inline=False)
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

        remove_user_birthday(користувач.guild.id, користувач.id)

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
                        
                        if користувач.joined_at:
                            kjoined = int(користувач.joined_at.timestamp())
                            kjoinedt = f"<t:{kjoined}:f> (<t:{kjoined}:R>)"
                        else:
                            kjoinedt = "Невідомо"

                        lembed = discord.Embed(title=f"{користувач} були викинуті зі серверу", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
                        lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
                        lembed.add_field(name="Модератор", value=модератор, inline=True)
                        lembed.add_field(name="Дата приєднання", value=kjoinedt, inline=False)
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

            if користувач.joined_at:
                kjoined = int(користувач.joined_at.timestamp())
                kjoinedt = f"<t:{kjoined}:f> (<t:{kjoined}:R>)"
            else:
                kjoinedt = "Невідомо"    

            lembed = discord.Embed(title=f"{користувач} покинули сервер", color=discord.Color.from_str("#ed3326"), timestamp=час_футер)
            lembed.add_field(name="Користувач", value=f"<@{користувач.id}>", inline=True)
            lembed.add_field(name="Дата приєднання", value=kjoinedt, inline=False)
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

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий