import discord
import random
from datetime import date
from discord.ext import commands
from discord import app_commands

class helpik(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="Розкаже, як працює команда, яка вам цікава")
    @app_commands.describe(aboutwhat="Оберіть команду")
    @app_commands.choices(aboutwhat=[
        app_commands.Choice(name="8ball", value="8ball"),
        app_commands.Choice(name="ai", value="ai"),
        app_commands.Choice(name="ban", value="ban"),
        app_commands.Choice(name="birthday", value="birthday"),
        app_commands.Choice(name="flipcoin", value="flipcoin"),
        app_commands.Choice(name="kick", value="kick"),
        app_commands.Choice(name="ping", value="ping"),
        app_commands.Choice(name="poll", value="poll"),
        app_commands.Choice(name="purge", value="purge"),
        app_commands.Choice(name="report", value="report"),
        app_commands.Choice(name="reminders", value="reminders"),
        app_commands.Choice(name="rgif", value="rgif"),
        app_commands.Choice(name="say", value="say"),
        app_commands.Choice(name="send_embed", value="send_embed"),
        app_commands.Choice(name="set_channel", value="set_channel"),
        app_commands.Choice(name="set_timezone", value="set_timezone"),
        app_commands.Choice(name="ship", value="ship"),
        app_commands.Choice(name="softwarn", value="softwarn"),
        app_commands.Choice(name="tempban", value="tempban"),
        app_commands.Choice(name="timeout", value="timeout"),
        app_commands.Choice(name="timezone", value="timezone"),
        app_commands.Choice(name="unban", value="unban"),
        app_commands.Choice(name="untimeout", value="untimeout"),
        app_commands.Choice(name="warn", value="warn"),
        app_commands.Choice(name="warnsclear", value="warnsclear"),


    ])
    async def help(self, interaction: discord.Interaction, aboutwhat: app_commands.Choice[str]):
        
        if aboutwhat.value == "8ball":
            answer = "Ця команда випадково зі списку відповідей намагається відповісти на будь-яке питання, яке ви б хотіли задати"
        elif aboutwhat.value == "ai":
            answer = ""
        elif aboutwhat.value == "ban":
            answer = ""
        elif aboutwhat.value == "birthday":
            answer = ""
        elif aboutwhat.value == "flipcoin":
            answer = ""
        elif aboutwhat.value == "kick":
            answer = ""
        elif aboutwhat.value == "ping":
            answer = ""
        elif aboutwhat.value == "poll":
            answer = ""
        elif aboutwhat.value == "purge":
            answer = ""
        elif aboutwhat.value == "report":
            answer = ""
        elif aboutwhat.value == "reminders":
            answer = ""
        elif aboutwhat.value == "rgif":
            answer = ""
        elif aboutwhat.value == "say":
            answer = ""
        elif aboutwhat.value == "send_embed":
            answer = ""
        elif aboutwhat.value == "set_channel":
            answer = ""
        elif aboutwhat.value == "set_timezone":
            answer = ""
        elif aboutwhat.value == "ship":
            answer = ""
        elif aboutwhat.value == "softwarn":
            answer = ""
        elif aboutwhat.value == "tempban":
            answer = ""
        elif aboutwhat.value == "timeout":
            answer = ""
        elif aboutwhat.value == "timezone":
            answer = ""
        elif aboutwhat.value == "unban":
            answer = ""
        elif aboutwhat.value == "untimeout":
            answer = ""
        elif aboutwhat.value == "warn":
            answer = ""
        elif aboutwhat.value == "warnsclear":
            answer = ""
        else:
            answer = "Перепрошую, не вдалося отримати відповідь про цю команду"
            
            


async def setup(bot):
    await bot.add_cog(helpik(bot))