import discord
import datetime
import random
from zoneinfo import ZoneInfo
from discord.ext import commands, tasks
from discord import app_commands
from jeisony import канал_днів_народження, get_guild_timezone, get_guild_birthdays, get_last_birthday_greeted, set_last_birthday_greeted, set_user_birthday
from jeisony import remove_user_birthday, update_user_activity

class birthdays(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bday_loop.start()

    def cog_unload(self):
        self.bday_loop.cancel()
    
    @app_commands.command(name="birthday", description="Встановіть ваше день народження :3")
    @app_commands.describe(день="Введіть день вашого дня народження (1-31)", місяць="Введіть місяць вашого дня народження (1-12)")
    @app_commands.describe(дія="Виберіть тип дії")
    @app_commands.guild_only()
    @app_commands.choices(дія=[
        app_commands.Choice(name="Додати день народження", value="add"),
        app_commands.Choice(name="Прибрати день народження", value="remove")
    ])
    
    async def birthday(self, interaction: discord.Interaction, дія: app_commands.Choice[str], день: int | None = None, місяць: int| None = None):

        if дія.value == "remove":
            дні_народження = get_guild_birthdays(interaction.guild.id)
            if str(interaction.user.id) not in дні_народження:
                embed = discord.Embed(description="⚠️ У вас ще не встановлено день народження", color=discord.Color.from_str("#e8cb38"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)

            remove_user_birthday(interaction.guild.id, interaction.user.id)

            embed = discord.Embed(description=f"✅ Успішно прибрано ваш день народження", color=discord.Color.from_str("#3feb45"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)


        if дія.value == "add":

            if день is None or місяць is None:
                embed = discord.Embed(description="⚠️ Треба ввести день та місяць вашого дня народження", color=discord.Color.from_str("#e8cb38"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)

            try:
                datetime.date(2000, місяць, день)
            except ValueError:
                embed = discord.Embed(description=f"⚠️ Не правильно введено дату: {день:02d}.{місяць:02d}", color=discord.Color.from_str("#e8cb38"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)

            rn_ts = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
            set_user_birthday(interaction.guild.id, interaction.user.id, день, місяць, last_active=rn_ts)
            embed = discord.Embed(description=f"✅ Успішно додано ваш день народження: {день:02d}.{місяць:02d}", color=discord.Color.from_str("#3feb45"))
            await interaction.response.send_message(embed=embed, ephemeral=True)
        
        else:
            embed = discord.Embed(description="⚠️ Щось пішло не так, не знайдено дію", color=discord.Color.from_str("#e8cb38"))
            await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @staticmethod
    def today_users(guild: discord.Guild, день: int, місяць: int):
        дні_народження = get_guild_birthdays(guild.id)
        вітати: list[discord.Member] = []

        for uid, info in дні_народження.items():
            if info.get("day") == день and info.get("month") == місяць:
                member = guild.get_member(int(uid))
                if member is not None:
                    вітати.append(member)
        return вітати

    @staticmethod
    def cleaning(guild: discord.Guild, now_ts: int):
        дні_народження = get_guild_birthdays(guild.id)
        for uid, info in list(дні_народження.items()):
            last_active = info.get("last_active")
            if isinstance(last_active, (int, float)) and not isinstance(last_active, bool):
                if now_ts - last_active > 31536000:    # 31536000 це 1 рік
                    remove_user_birthday(guild.id, int(uid))
    
    @tasks.loop(seconds=45)
    async def bday_loop(self):
        now_ts = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
        for guild in self.bot.guilds:
            timez = get_guild_timezone(guild.id)
            rn = datetime.datetime.now(ZoneInfo(timez))
            rnday = rn.strftime("%Y-%m-%d")
        
            if rn.hour < 12 or get_last_birthday_greeted(guild.id) == rnday:
                continue
            self.cleaning(guild, now_ts)
            canal = канал_днів_народження(guild)
            if not canal:
                continue

            побажання=["Нехай сьогодні буде особливо багато приємностей ^^", "Бажаємо побільше веселих моментів і поменше турбот :3",
            "Нехай удача завжди буде на твоєму боці ^^", "Нехай у житті завжди знаходиться місце для радості –ω–",
            "Бажаємо пухнастого настрою та чудових пригод :3", "Бажаємо побільше пухнастого щастя та приємних сюрпризів –ω–",
            "Бажаємо побільше веселих моментів і сміливості завжди бути собою ^^", "Бажаємо ніколи не втрачати свою унікальність та побільше пухнастих веселощів :3",
            "Бажаємо багато смаколиків, відпочинку та гарного настрою –ω–", "Нехай твої лапки завжди ведуть до чогось хорошого та бажаємо багато смаколиків :3",
            "Нехай твої вушка завжди чують лише хороші новини і бажаємо побільше веселих моментів ^^", "Бажаємо затишних вечорів, приємних зустрічей і щирих посмішок –ω–"]

            побажання_дня = random.choice(побажання)

        
            вітати = self.today_users(guild, rn.day, rn.month)
            if вітати:
                mentions = ", ".join(user.mention for user in вітати)
                embed = discord.Embed(title="🎉 З днем народження!", description=f"Сьогодні мають день народження: {mentions}!",
                color=discord.Color.from_str("#f5b82e"))
                embed.add_field(name="Побажання", value=побажання_дня)
                embed.set_footer(text=guild.name)
                try:
                    await canal.send(content=mentions, embed=embed)
                except discord.Forbidden:
                    continue
            set_last_birthday_greeted(guild.id, rnday)

    
    @bday_loop.before_loop
    async def before_bday_loop(self):
        await self.bot.wait_until_ready()


async def setup(bot):
    await bot.add_cog(birthdays(bot))

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий