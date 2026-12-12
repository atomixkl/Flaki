import discord
import re
from urllib.parse import urlparse
from discord.ext import commands
from discord import app_commands

class sendik(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


    @app_commands.command(name="say", description="Скажіть будь-що від ім'я бота")
    @app_commands.default_permissions(administrator=True)
    async def say(self, interaction: discord.Interaction, повідомлення: app_commands.Range[str, 1, 2000]):
        try:
            await interaction.channel.send(повідомлення)
            embed = discord.Embed(description="✅ Успішно надіслано повідомлення", color=discord.Color.from_str("#3feb45"))
            await interaction.response.send_message(embed=embed, ephemeral=True)

        except discord.Forbidden:
            await interaction.response.send_message("У мене немає прав, щоб насилати повідомлення, або канал має обмежений доступ для мене", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("Щось пішло не так", ephemeral=True)



    @app_commands.command(name="send_embed", description="Надішліть ембед від ім'я бота")
    @app_commands.default_permissions(administrator=True)
    async def send_embed(self, interaction: discord.Interaction,
    заголовок: app_commands.Range[str, 1, 256] | None = None,
    url_заголовок: str | None = None,
    опис: app_commands.Range[str, 1, 4096] | None = None,
    назва_поля: app_commands.Range[str, 1, 256] | None = None,
    текст_поля: app_commands.Range[str, 1, 1024] | None = None,
    футер: app_commands.Range[str, 1, 2048] | None = None,
    зображення: str | None = None,
    hex_колір: str | None = None):

        if not interaction.user.guild_permissions.administrator:
            embed = discord.Embed(description="❌ Ви немаєте прав, аби використовувати цю команду", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        if not any([заголовок, опис, назва_поля, текст_поля, футер, зображення]):
            embed = discord.Embed(description="⚠️ Треба обрати хоча б один параметр", color=discord.Color.from_str("#e8cb38"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)


        if hex_колір:
            hexik = hex_колір.strip()
            if not hexik.startswith("#"):
                hexik = f"#{hexik}"
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", hexik):
                embed = discord.Embed(description="⚠️ Не правильний формат HEX-коду. Формати: e4477c, #3FEB45", color=discord.Color.from_str("#e8cb38"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)
            колір = discord.Color.from_str(hexik)
        else:
            колір = discord.Color.from_str("#7a7fff")


        if url_заголовок:
            zahulr = url_заголовок.strip()
            if not zahulr.startswith(("http://", "https://")):
                zahulr = f"https://{zahulr}"

            parse = urlparse(zahulr)
            if parse.scheme not in ("http", "https") or not parse.netloc or "." not in parse.netloc:
                embed = discord.Embed(description="⚠️ Введено неправильне посилання. Приклад: https://discord.com", color=discord.Color.from_str("#e8cb38"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)
            url_заголовок = zahulr


        if зображення:
            image_url = зображення.strip()
            if not image_url.startswith(("http://", "https://")):
                image_url = f"https://{image_url}"

            image_parse = urlparse(image_url)
            if image_parse.scheme not in ("http", "https") or not image_parse.netloc or "." not in image_parse.netloc:
                embed = discord.Embed(description="⚠️ Введено неправильне посилання на зображення. Приклад: https://cdn.discordapp.com//attachments/yourimage.jpg",
                color=discord.Color.from_str("#e8cb38"))
                return await interaction.response.send_message(embed=embed, ephemeral=True)
            зображення = image_url



        if назва_поля and not текст_поля or текст_поля and not назва_поля:
            embed = discord.Embed(description="⚠️ Ви не вказали назву поля чи текст поля", color=discord.Color.from_str("#e8cb38"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        

        try:

            embed = discord.Embed(title=заголовок, url=url_заголовок, description=опис, color=колір)
            if зображення:
                embed.set_thumbnail(url=зображення)
            if назва_поля and текст_поля:
                embed.add_field(name=назва_поля, value=текст_поля, inline=False)
            if футер:
                embed.set_footer(text=футер)

            await interaction.channel.send(embed=embed)

        except discord.Forbidden:
            embed = discord.Embed(description="❌ У мене немає прав, щоб надіслати повідомлення", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        except discord.HTTPException:
            embed = discord.Embed(description="❌ Не вдалося надіслати через помилку Discord API", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        sembed = discord.Embed(description="✅ Успішно надіслано ембед", color=discord.Color.from_str("#3feb45"))
        await interaction.response.send_message(embed=sembed, ephemeral=True)



async def setup(bot):
    await bot.add_cog(sendik(bot))

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий