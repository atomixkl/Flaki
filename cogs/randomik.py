import discord
import random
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
                return await interaction.response.send_message("Початкове число повинно бути менше за кінцеве", ephemeral=True)

            rnum = random.randint(від, до)
            embed = discord.Embed(title=f"Випало число: {rnum}!", color=discord.Color.from_str("#a81ced")).set_footer(text="♾️ Обирання рандомного числа")
            await interaction.response.send_message(embed=embed, ephemeral=приховано)
        except Exception:
            return await interaction.response.send_message("Щось пішло не так", ephemeral=True)



async def setup(bot):
    await bot.add_cog(randomik(bot))