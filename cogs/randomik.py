import discord
import random
from datetime import date
from discord.ext import commands
from discord import app_commands

class randomik(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="flipcoin", description="Випаде тризуб або число?")
    @app_commands.describe(приховано="Можете застосувати команду приватно")
    async def coin(self, interaction: discord.Interaction, приховано: bool = False):
        ls = ["Випав тризуб!", "Випало число!"]
        rls = random.choice(ls)
        embed = discord.Embed(title=rls, color=discord.Color.from_str("#ffe433")).set_footer(text="🪙 Підкидання монетки")
        await interaction.response.send_message(embed=embed, ephemeral=приховано)



    @app_commands.command(name="rnumber", description="Отримайте рандомне число")
    @app_commands.describe(від="Від якого числа обрати", до="До якого обрати", приховано="Можете застосувати команду приватно")
    async def rnumber(self, interaction: discord.Interaction, від: int, до: int, приховано: bool = False):
        try:
            if від > до:
                embed = discord.Embed(description="Початкове число повинно бути менше за кінцеве", color=discord.Color.from_str("#ebe23f"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)

            rnum = random.randint(від, до)
            embed = discord.Embed(title=f"Випало число: {rnum}!", color=discord.Color.from_str("#a81ced")).set_footer(text="♾️ Обирання рандомного числа")
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except discord.HTTPException:
            return await interaction.response.send_message("Щось пішло не так", ephemeral=True)


    @app_commands.command(name="8ball", description="Запитайте пораду у магічної кулі")
    @app_commands.describe(повідомлення="Ваше питання до кулі")
    async def ball8(self, interaction: discord.Interaction, повідомлення: str, приховано: bool = False):

        frazy = ["Безперечно", "Вирішено наперед", "Жодних сумнівів", "Безумовно так", "Можете бути впевнені у цьому", "Мені здається, що так",
        "Найімовірніше", "Навіть не вагайся", "Доля вже підморгнула тобі", "Хороші перспективи", "Знаки кажуть, що так", "Так", "Зірки на твоєму боці",
        "Усе складеться на твою користь", "Однозначно в яблучко",

        "Поки не ясно, спробуй знову", "Запитай пізніше", "Відповідь уже в тобі", "Всесвіт ще не визначився", "Цікаво, але час ще не настав",  
        "Краще не розповідати", "Зараз не можна передбачити", "Сконцентруйся і запитай знову", "Знаки ще не склалися",

        "Навіть не думай", "Моя відповідь - ні", "Сьогодні не твій день для цього",
        "За моїми даними - ні", "Перспективи не дуже хороші", "Дуже сумнівно", "Краще не ризикувати"]
        obrfraza = random.choice(frazy)

        повідомлення = повідомлення.capitalize()
        embed = discord.Embed(color=discord.Color.from_str("#a81ced")).set_footer(text="🎱 Магічна куля")
        embed.add_field(name="Питання", value=повідомлення, inline=False)
        embed.add_field(name="Відповідь", value=obrfraza, inline=False)

        await interaction.response.send_message(embed=embed, ephemeral=приховано)


    @app_commands.command(name="ship", description="Перевірте сумісність учасників (Не сприймайте всерйоз)")
    @app_commands.describe(користувач1="Оберіть першого користувача", користувач2="Оберіть другого користувача", приховано="Можете застосувати команду приватно")
    async def ship(self, interaction: discord.Interaction, користувач1: discord.Member, користувач2: discord.Member, приховано: bool = False):

        rper = користувач1.id + користувач2.id + date.today().toordinal()
        per = random.Random(rper).randint(0, 100)

        if користувач1.id == користувач2.id:
            per = 100
            відповідь = "Завжди на всі 100% із собою :3"
        elif per == 0:
            відповідь = "Повний нуль, взагалі не зійшлося..."
        elif per <= 20:
            відповідь = "Хіба що просто друзі –w–"
        elif per <= 40:
            відповідь = "Таке собі, але все можливо"            
        elif per <= 60:
            відповідь = "Непогано, але треба більше часу OwO"
        elif per <= 80:
            відповідь = "Дуже хороша сумісність, уже на одній хвилі UwU"
        elif per < 100:
            відповідь = "Майже ідеальна пара, ви пасуєте одне одному ^^"
        else:
            відповідь = "100% влучання, ви створені одне для одного :3"

        try:
            embed = discord.Embed(description=f"💖 {користувач1.mention} + {користувач2.mention}", color=discord.Color.from_str("#e4477c")).set_footer(text="💫 Перевірка сумісності")
            embed.add_field(name=f"Сумісність: {per}%", value=відповідь, inline=False)
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except discord.HTTPException:
            return await interaction.response.send_message("Щось пішло не так", ephemeral=True)



async def setup(bot):
    await bot.add_cog(randomik(bot))

