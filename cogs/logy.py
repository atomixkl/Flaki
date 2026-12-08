import discord
from discord.ext import commands
from discord import app_commands
from jeisony import set_guild_log_channel_id, get_guild_log_channel_id

class logy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="set_logs_channel", description="Встановіть канал для лоґів")
    @app_commands.describe(канал="Оберіть канал, куди будуть надходити лоґи")
    @app_commands.guild_only()
    @app_commands.default_permissions(administrator=True)
    async def set_logs_channel(self, interaction: discord.Interaction, канал: discord.TextChannel):

        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("У вас немає прав, щоб використовувати цю команду", ephemeral=True)

        everyonecanal = канал.permissions_for(interaction.guild.default_role)
        if everyonecanal.view_channel:
            return await interaction.response.send_message("Цей канал відкритий для @everyone. Оберіть приватний канал тільки для модераторів", ephemeral=True)
            
        if interaction.guild.me:
            permissions = канал.permissions_for(interaction.guild.me)

        if not permissions.view_channel or not permissions.send_messages:
            return await interaction.response.send_message(f"У мене немає прав переглядати канал або надсилати повідомлення в {канал.mention}", ephemeral=True)

        set_guild_log_channel_id(interaction.guild.id, канал.id)
        
        log_canal = get_guild_log_channel_id(interaction.guild.id)
        lcanal = interaction.guild.get_channel(log_canal) if log_canal else None

        if isinstance(lcanal, discord.TextChannel):
            embed = discord.Embed(description=f"Було змінено канал для лоґів на {lcanal.mention}", color=discord.Color.from_str("#344feb"))
            try:
                await lcanal.send(embed=embed)
            except discord.Forbidden:
                return await interaction.response.send_message(f"У мене не достатньо прав, аби надсилати", ephemeral=True)
                
        await interaction.response.send_message(f"✅ Успішно встановлено канал для лоґів: {канал.mention}", ephemeral=True)


async def setup(bot):
    await bot.add_cog(logy(bot))