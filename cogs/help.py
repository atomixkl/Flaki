import discord
from discord.ext import commands
from discord import app_commands

class helpik(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="Розкаже, як працює команда, яка вам цікава")
    @app_commands.describe(прощо="Оберіть команду")
    @app_commands.choices(прощо=[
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
    async def help(self, interaction: discord.Interaction, прощо: app_commands.Choice[str]):
        
        if прощо.value == "8ball":
            answer = "Ця команда випадково зі списку відповідей намагається відповісти на будь-яке питання, яке ви б хотіли задати"
        elif прощо.value == "ai":
            answer = "Через API штучного інтелекту, ця команда надсилає ваш запит до моделі штучного інтелекту, яка повертає вам відповідь"
        elif прощо.value == "ban":
            answer = "Ця команда дозволяє забанити користувача на сервері. Після виконання команди, користувач буде заблокований і не зможе взаємодіяти з сервером"
        elif прощо.value == "birthday":
            answer = "Ця команда дозволяє встановити дату вашого дня народження, щоб ви могли отримати привітання у цей день. Ви можете встановити дату спочатку ввівши день, а потім місяць вашого народження"
        elif прощо.value == "flipcoin":
            answer = "Ця команда випадково кидає монету і відображає результат."
        elif прощо.value == "kick":
            answer = "Ця команда дозволяє видалити користувача з сервера. Після виконання команди, користувач буде видалений, але зможе приєднатися до сервера знову, якщо отримає запрошення"
        elif прощо.value == "ping":
            answer = "Ця команда вимірює затримку між ботом і сервером Discord, а також показує час відповіді бота на команду"
        elif прощо.value == "poll":
            answer = "Ця команда дозволяє створювати опитування на сервері. Ви можете задати питання, а користувачі зможуть проголосувати за них"
        elif прощо.value == "purge":
            answer = "Ця команда дозволяє видаляти повідомлення на сервері. Ви можете вказати кількість повідомлень, які потрібно видалити, і бот видалить їх (максимальна кількість за один раз становить 100), якщо повідомлення старше 14 днів, то вони будуть видалятися у повільному темпі"
        elif прощо.value == "report":
            answer = "З цією командою будь-який учасник сервера може повідомити про користувача, який порушує правила сервера. Після виконання команди, бот надішле повідомлення модераторам сервера з інформацією про порушника та причиною"
        elif прощо.value == "reminders":
            answer = "З цією командою ви можете керувати нагадуваннями на сервері. Ви можете додавати нові нагадування, переглядати список існуючих нагадувань та видаляти їх"
        elif прощо.value == "rgif":
            answer = "Ця команда відправляє випадкову ґіфку з автоського списку власника бота. Ви також можете її використовувати, аби знайти класні ґіфки для себе"
        elif прощо.value == "say":
            answer = "З цією командою ви можете надіслати повідомлення від імені бота. Ви можете вказати текст повідомлення, і бот надішле його у канал, де була виконана команда"
        elif прощо.value == "send_embed":
            answer = "Ця команда дозволяє надсилати повідомлення у форматі embed. Ви можете вказати заголовок, опис, колір та інші параметри embed-повідомлення, і бот надішле його у канал, де була виконана команда"
        elif прощо.value == "set_channel":
            answer = "З цією командою ви можете встановити канал для певних повідомлень або подій на сервері. Ви можете вказати канал, і бот буде надсилати повідомлення у цей канал"
        elif прощо.value == "set_timezone":
            answer = "З цією командою ви можете встановити часовий пояс для сервера. Ви можете вказати часовий пояс у форматі Континент/Столиця, і бот буде використовувати його для відображення часу у повідомленнях та подіях на сервері"
        elif прощо.value == "ship":
            answer = "Ця команда випадково оцінює сумісність двох користувачів на сервері. Ви можете вказати двох користувачів, і бот визначить їхню сумісність за допомогою випадкового алгоритму. Не сприймате цей результат серйозно, це лише розважальна команда"
        elif прощо.value == "softwarn":
            answer = "Ця команда дозволяє попередити користувача про порушення правил сервера. Після виконання команди, бот надішле повідомлення з попередженням, без будь-якого виду покарання, як звичайна команда warn"
        elif прощо.value == "tempban":
            answer = "Ця команда дозволяє тимчасово забанити користувача на сервері. Ви можете вказати тривалість бану, і після закінчення цього часу користувач буде автоматично розбанений"
        elif прощо.value == "timeout":
            answer = "Ця команда дозволяє тимчасово обмежити взаємодіяння користувача зі сервером. Ви можете вказати тривалість, і після закінчення цього часу користувач знову зможе взаємодіяти з сервером"
        elif прощо.value == "timezone":
            answer = "Ця команда дозволяє переглянути поточний часовий пояс сервера, тож буде приватно надіслано повідомлення з інформацією про нього. Ви також можете встановити новий часовий пояс за допомогою команди set_timezone"
        elif прощо.value == "unban":
            answer = "Ця команда дозволяє розбанити користувача на сервері тільки по його ID в Discord. Після виконання команди, користувач буде повністю розблокований, також працює на користувачів, які були забанені тимчасово за допомогою команди tempban"
        elif прощо.value == "untimeout":
            answer = "Ця команда дозволяє зняти обмеження взаємодії користувача зі сервером, що було видано за допомогою команди timeout. Після виконання команди, користувач знову зможе взаємодіяти з сервером"
        elif прощо.value == "warn":
            answer = "Ця команда дозволяє попередити користувача про порушення правил сервера. Після виконання команди, буде надіслано повідомлення з попередженням, а також збільшить кількість попереджень користувача на сервері. Якщо кількість попереджень досягає 3, то йому буде виданий таймаут і кількість попереджень буде скинута"
        elif прощо.value == "warnsclear":
            answer = "Ця команда повністю скидає кількість попереджень користувача на сервері"
        else:
            answer = "Перепрошую, не вдалося отримати відповідь про цю команду"
        
        embed = discord.Embed(title=f"Інформація про команду {прощо.value}", description=answer, color=discord.Color.from_str("#344feb"))
        await interaction.response.send_message(embed=embed, ephemeral=True)
            
            


async def setup(bot):
    await bot.add_cog(helpik(bot))

# #ed3326 Червоний
# #eb8a3f Помаранчевий
# #e8cb38 Жовтий
# #3feb45 Зелений
# #344feb Cиній
# #a81ced Фіолетовий
# #e4477c Рожевий
