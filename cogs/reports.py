import discord
import datetime
from discord.ext import commands
from discord import app_commands
from jeisony import set_report_channel, get_report_channel

class reports(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="report", description="Надішліть адміністрації репорт")
    @app_commands.guild_only()
    @app_commands.describe(користувач="На кого подається скарга", скарга="Розкажіть порушення", доказ="Додайте доказ порушення")
    async def report(self, interaction: discord.Interaction, користувач: discord.Member, скарга: app_commands.Range[str, 1, 1024],
    доказ: discord.Attachment = None):

        await interaction.response.defer(ephemeral=True)

        if користувач.id == interaction.user.id:
            embed = discord.Embed(description=f"❌ Не можна надіслати скаргу на самого себе", color=discord.Color.from_str("#ed3326"))
            return await interaction.followup.send(embed=embed, ephemeral=True)
        
        if користувач.bot:
            embed = discord.Embed(description=f"❌ Не можна надіслати скаргу на бота", color=discord.Color.from_str("#ed3326"))
            return await interaction.followup.send(embed=embed, ephemeral=True)
        

        canal_id = get_report_channel(interaction.guild.id)
        if canal_id is None:
            embed = discord.Embed(description="⚠️ На цьому сервері не налаштований канал для репортів. Адміністратор може налаштувати за допомогою /set_channel",
            color=discord.Color.from_str("#e8cb38"))
            return await interaction.followup.send(embed=embed, ephemeral=True)
        
        report_canal = interaction.guild.get_channel(canal_id)
        if not isinstance(report_canal, discord.TextChannel):
            embed = discord.Embed(description=f"❌ Налаштований канал репортів не знайдено або він більше не є текстовим каналом.",
            color=discord.Color.from_str("#ed3326"))
            return await interaction.followup.send(embed=embed, ephemeral=True)

        час_футер = datetime.datetime.now(datetime.timezone.utc)    

        embed = discord.Embed(title="Надійшла скарга", color=discord.Color.from_str("#eb8a3f"), timestamp=час_футер)

        embed.add_field(name="На кого скарга", value=f"{користувач.mention}", inline=True)
        embed.add_field(name="Від кого", value=f"{interaction.user.mention}", inline=True)
        embed.add_field(name="З якого каналу", value=interaction.channel.mention if isinstance (interaction.channel, discord.TextChannel) else "Невідомо",
        inline=False)
        embed.add_field(name="Причина", value=скарга or "Не вказана", inline=False)
        embed.set_thumbnail(url=користувач.display_avatar.url)
        embed.set_footer(text=f"{interaction.guild.name}")

        files: list[discord.File] = []
        if доказ is not None:
            if доказ.content_type and доказ.content_type.startswith("image/"):
                file = await доказ.to_file()
                files.append(file)
                embed.set_image(url=f"attachment://{file.filename}")
            else:
                embed = discord.Embed(description="⚠️ Доказ має бути зображенням (PNG, JPG, WEBP тощо)", color=discord.Color.from_str("#e8cb38"))
                return await interaction.followup.send(embed=embed, ephemeral=True)

        try:
            await report_canal.send(embed=embed, files=files)

        except discord.Forbidden:
            embed = discord.Embed(description="❌ У мене немає прав, щоб надіслати повідомлення", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        except discord.HTTPException:
            embed = discord.Embed(description="❌ Не вдалося надіслати скаргу через помилку Discord API", color=discord.Color.from_str("#ed3326"))
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        sembed = discord.Embed(description="✅ Успішно надіслано скаргу модераторам", color=discord.Color.from_str("#3feb45"))
        await interaction.followup.send(embed=sucembed, ephemeral=True)



async def setup(bot):
    await bot.add_cog(reports(bot))

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий