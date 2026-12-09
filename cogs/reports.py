import discord
import datetime
from discord.ext import commands
from discord import app_commands
from jeisony import set_report_channel, get_report_channel

class reports(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="set_reports_channel", description="Налаштуйте канали івентів")
    @app_commands.describe(канал="Оберіть канал, куди будуть надходити скарги")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def set_reports_channel(self, interaction: discord.Interaction, канал: discord.TextChannel):

        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("У вас немає прав, щоб використовувати цю команду", ephemeral=True)

        if interaction.guild.me:
            permissions = канал.permissions_for(interaction.guild.me)

        if not permissions.view_channel or not permissions.send_messages:
            return await interaction.response.send_message(f"У мене немає прав переглядати канал або надсилати повідомлення в {канал.mention}", ephemeral=True)

        everyonecanal = канал.permissions_for(interaction.guild.default_role)
        if everyonecanal.view_channel:
            return await interaction.response.send_message("Цей канал відкритий для @everyone. Оберіть приватний канал тільки для модераторів", ephemeral=True)

        set_report_channel(interaction.guild.id, канал.id)
        await interaction.response.send_message(f"✅ Успішно встановлено канал для репортів: {канал.mention}", ephemeral=True)



    @app_commands.command(name="report", description="Надішліть адміністрації репорт")
    @app_commands.guild_only()
    @app_commands.describe(користувач="На кого подається скарга", скарга="Розкажіть порушення", доказ="Додайте доказ порушення")
    async def report(self, interaction: discord.Interaction, користувач: discord.Member, скарга: app_commands.Range[str, 1, 1024],
    доказ: discord.Attachment = None):

        await interaction.response.defer(ephemeral=True)

        if користувач.id == interaction.user.id:
            return await interaction.followup.send("Не можна надіслати скаргу на самого себе", ephemeral=True)
        
        if користувач.bot:
            return await interaction.followup.send("Не можна надіслати скаргу на бота", ephemeral=True)
        

        canal_id = get_report_channel(interaction.guild.id)
        if canal_id is None:
            return await interaction.followup.send("""На цьому сервері не налаштований канал для репортів. Адміністратор може налаштувати за допомогою /set_report_channel.""", ephemeral=True)
        
        report_canal = interaction.guild.get_channel(canal_id)
        if not isinstance(report_canal, discord.TextChannel):
            return await interaction.followup.send("Налаштований канал репортів не знайдено або він більше не є текстовим каналом.", ephemeral=True)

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
                return await interaction.followup.send("Доказ має бути зображенням (PNG, JPG, WEBP тощо).", ephemeral=True)

        try:
            await report_canal.send(embed=embed, files=files)

        except discord.Forbidden:
            return await interaction.followup.send("У мене немає прав, щоб надіслати скаргу на канал для репортів", ephemeral=True)
        except discord.HTTPException:
            return await interaction.followup.send("Не вдалося надіслати скаргу через помилку Discord api", ephemeral=True)

        await interaction.followup.send("✅ Успішно надіслано скаргу модераторам", ephemeral=True)



async def setup(bot):
    await bot.add_cog(reports(bot))

# #eb8a3f Помаранчевий
