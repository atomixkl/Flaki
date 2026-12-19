# Flaki

### Flaki can be used for:

**1. Moderation:**

* 1.1 Ban
    
* 1.2 Temp ban and temp ban list

* 1.3 Kick

* 1.4 Warn, soft warn, clear warns and warn list

* 1.5 Timeout

* 1.6 Purge

**2. Fun:**

* Flip the coin, magic 8-ball, shipping, choosing random number

**3. Interactions:**

* People can interact with each other with commands 

**4. AI:**

* You can ask anything AI with its own personality

**5. Send messages as the bot:**

* Regular texts and embeds

**6. People can set their birthday:**

* Bot will send congratulations in chat

**7. Logging important moderation and events:**

* Bot will send them to your configured logging channel

## How to try:
1. Create a bot in [Discord Developer Portal](https://discord.com/developers/home) with "New application"
2. Next after creating a bot, go to the "Installation" tab in overview menu
3. Disable "User install" and in scopes with application.commands select "bot", after that in permissions select "Administrator"
4. Copy "Install link"
5. In "Bot" section turn on "Presence Intent", "Server Members Intent", "Message Content Intent" and reset the token after that copy it
6. For AI go to [Google AI Studio](https://aistudio.google.com/api-keys) and create api key
7. Git clone project:
```
git clone https://github.com/atomixkl/Flaki
```
8. Download required libraries:
```
pip install discord.py openai python-dotenv
``` 
9. Create .env file and paste your bot token and Gemini api key:
```
DS_TOKEN="Your Discord bot token"
GMN_KEY="Your Gemini api key"
```
10. Launch it!:
```
python Flaki.py
```

### Important: some commands require administrator permissions to use

(If you don't have any commands, you should reload Discord with Ctrl + R)


## How to configure bot on your server:

**1. Set your server timezone (needed to send birthday announcements at the right time):**

* Use /set_timezone and enter your "Continent/Capital" for example: "Europe/Berlin"

**2. Set all needed channels:**

* Use /set_channel and set all 4 channels by selecting each type for correct channel: birthdays, greetings, reports and logs.
* Important: reports and logs channels should be for moderators only 


### Planned features for bot:

**1. Counting game**

**2. Leveling system**

**3. Reminders**

**4. Improved interactions**


### Flaki is built with Python and uses built-in Python modules that don't require installation:

*   json, zoneinfo, datetime, time, asyncio, os, random, re, urllib.parse, aiohttp



