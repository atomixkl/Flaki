import discord
import random
import aiohttp
from discord.ext import commands
from discord import app_commands

class vzajemodiji(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="hug", description="Обійміть користувача")
    async def hug(self, interaction: discord.Interaction, користувач: discord.Member):

        gifky = [
        "https://static2.klipy.com/ii/e293a233a303a98e471f78d04e13a1b0/ba/1d/anJe7cZh.gif",
        "https://static2.klipy.com/ii/da290b156d64898341638f3c299e7478/ff/93/5sQUvdXu.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/a6/5b/024vVAokiCm3He.gif",
        "https://static.klipy.com/ii/e293a233a303a98e471f78d04e13a1b0/b5/89/O7XkWHml.gif",
        "https://static.klipy.com/ii/2f34308bfc69e8c858753b83566e3ab4/17/27/kcvoAHXRBNi2PWW.gif",
        "https://static.klipy.com/ii/8ce8357c78ea940b9c2015daf05ce1a5/c0/c8/pKOWUtNR.gif",
        "https://static.klipy.com/ii/806058dc2bb1252215f5013346b7dd2c/a8/df/bG1w81bBv3rRCvvr.gif",
        "https://static.klipy.com/ii/a8ada81afc59159ea5c8927feffa2e31/84/39/hpDpYrT1Veha4XG8.gif"

        ]
        rgif=None
        if random.random() < 0.5:
            rgif = random.choice(gifky)
        else:
            tout=aiohttp.ClientTimeout(total=5)
            async with aiohttp.ClientSession(timeout=tout) as s:
                try:
                    async with s.get("https://nekos.best/api/v2/hug") as r:
                        if r.status == 200:
                            data = await r.json()
                            gifs = data.get("results") or []
                            if gifs:
                                rndgif = random.choice(gifs)
                                rgif = rndgif.get("url")
                except (aiohttp.ClientError, TimeoutError):
                    rgif=None
        if not rgif:
            rgif = random.choice(gifky)

        embed = discord.Embed(description=f"**{interaction.user.mention} обійняли {користувач.mention}**", color=discord.Color.from_str("#e4477c"))
        embed.set_image(url=rgif)
        print(rgif)
        await interaction.response.send_message(content=користувач.mention, embed=embed)


    @app_commands.command(name="cuddle", description="Обійміть користувача")
    async def cuddle(self, interaction: discord.Interaction, користувач: discord.Member):

        gifky = [
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/a6/d3/pQbVOhjmY6IMAxxykA.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/24/83/RKNXaszfm6XL3.gif",
        "https://static2.klipy.com/ii/71b2873e478b9d8d0482ea3ec777ba7f/b0/f6/IBieSXmf.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/5d/29/Dw96Wd5mWMj6O9r.gif",
        "https://static2.klipy.com/ii/2f34308bfc69e8c858753b83566e3ab4/17/27/AzmHjRWrK2ebNswMa.gif",
        "https://cdn.discordapp.com/attachments/1228419662811893790/1552806675751379014/95664806_Uq1xaoKKpYOpJTz.gif",
        "https://tenor.com/view/furry-cute-cuddle-meow-cat-gif-16918629293451030124"

        ]

        rgif=None
        if random.random() < 0.5:
            rgif = random.choice(gifky)
        else:
            tout=aiohttp.ClientTimeout(total=5)
            async with aiohttp.ClientSession(timeout=tout) as s:
                try:
                    async with s.get("https://nekos.best/api/v2/cuddle") as r:
                        if r.status == 200:
                            data = await r.json()
                            gifs = data.get("results") or []
                            if gifs:
                                rndgif = random.choice(gifs)
                                rgif = rndgif.get("url")
                except (aiohttp.ClientError, TimeoutError):
                    rgif=None
        if not rgif:
            rgif = random.choice(gifky)
        embed = discord.Embed(description=f"**{interaction.user.mention} обійняли {користувач.mention}**", color=discord.Color.from_str("#e4477c"))
        embed.set_image(url=rgif)
        print(rgif)
        await interaction.response.send_message(content=користувач.mention, embed=embed)


    @app_commands.command(name="pet", description="Погладьте користувача")
    async def pet(self, interaction: discord.Interaction, користувач: discord.Member):

        gifky = [
        "https://static2.klipy.com/ii/4e7bea9f7a3371424e6c16ebc93252fe/83/ac/KhlmotLP4bRD9.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/c1/58/BF2vY1vZXqt7.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/90/6f/Mil8duolhutj63Yy.gif",
        "https://static2.klipy.com/ii/e293a233a303a98e471f78d04e13a1b0/c2/b1/sDk1NZ06.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/0f/e3/QmKlFzi6M2brR.gif",
        "https://cdn.discordapp.com/attachments/1091441098829856949/1568512191735402546/X2Twitter.com_Pl6CClPx4G0tcE02_720p.gif",
        "https://cdn.discordapp.com/attachments/1259635449773818087/1371910998797320222/15CopyA4E794E-ezgif.com-video-to-gif-converter.gif",
        "https://cdn.discordapp.com/attachments/1447644388590092462/1455229605937156116/TlkNJDU.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/a4/6d/nH7q41KIrvdkMl0Y9ZOk.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/51/1d/Dfvpu8dfu7pCnJ.gif",
        "https://cdn.discordapp.com/attachments/1335157147130003532/1578844352288129044/TwsfTSjrvDHltPFe.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/d7/59/1JDj9Gxaj0E1JdweHPR.gif",
        "https://cdn.discordapp.com/attachments/1329369053696888843/1452244172223418439/Happy_headpats.gif",
        "https://static.klipy.com/ii/f2418c18bcce1850365b13c6a1a83808/10/14/VJN9ADM3JB0Vx3vO.gif"


        ]
        rgif=None
        if random.random() < 0.3:
            rgif = random.choice(gifky)
        else:
            tout=aiohttp.ClientTimeout(total=5)
            async with aiohttp.ClientSession(timeout=tout) as s:
                try:
                    async with s.get("https://nekos.best/api/v2/pet") as r:
                        if r.status == 200:
                            data = await r.json()
                            gifs = data.get("results") or []
                            if gifs:
                                rndgif = random.choice(gifs)
                                rgif = rndgif.get("url")
                except (aiohttp.ClientError, TimeoutError):
                    rgif=None
        if not rgif:
            rgif = random.choice(gifky)

        embed = discord.Embed(description=f"**{interaction.user.mention} погладили {користувач.mention}**", color=discord.Color.from_str("#e4477c"))
        embed.set_image(url=rgif)
        print(rgif)
        await interaction.response.send_message(content=користувач.mention, embed=embed)


    @app_commands.command(name="kiss", description="Цьомніть користувача")
    async def kiss(self, interaction: discord.Interaction, користувач: discord.Member):

        gifky = [
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/40/91/pfS7SfsHvg4s.gif",
        "https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/25/4f/XTipzxtbQ0pOI.gif",
        "https://cdn.discordapp.com/attachments/1393267430876512266/1580532452815011840/furryrfks.gif",
        "https://cdn.discordapp.com/attachments/1393267430876512266/1580949818547773460/cyomchik.gif"

        ]

        rgif=None
        if random.random() < 0.4:
            rgif = random.choice(gifky)
        else:
            tout=aiohttp.ClientTimeout(total=5)
            async with aiohttp.ClientSession(timeout=tout) as s:
                try:
                    async with s.get("https://nekos.best/api/v2/kiss") as r:
                        if r.status == 200:
                            data = await r.json()
                            gifs = data.get("results") or []
                            if gifs:
                                rndgif = random.choice(gifs)
                                rgif = rndgif.get("url")
                except (aiohttp.ClientError, TimeoutError):
                    rgif=None
        if not rgif:
            rgif = random.choice(gifky)

        embed = discord.Embed(description=f"**{interaction.user.mention} поцілували {користувач.mention}**", color=discord.Color.from_str("#e4477c"))
        embed.set_image(url=rgif)
        print(rgif)
        await interaction.response.send_message(content=користувач.mention, embed=embed)

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий

async def setup(bot):
    await bot.add_cog(vzajemodiji(bot))