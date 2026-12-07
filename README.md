# Flaki

### Flaki can be used for:

**1. Moderation:**

* 1.1 Ban
    
* 1.2 Temp ban and temp ban list

* 1.3 Kick

* 1.4 Warn (with customizability), soft warn, clear warns and warn list

* 1.5 Timeout

* 1.6 Purge

**2. Fun:**

* Flip the coin, choosing random number

**3. Interactions:**

* People can interact with each other with commands 

**4. AI:**

* You can ask anything AI with its own personality

**5. Send messages as the bot:**

* Regular texts and embeds

**6. People can set their birthday:**

* Bot will send congratulations in chat

**7. Logging important moderation and bot events:**

* Bot will send them to your configured logging channel

## How to try:
1. Create a bot in Discord Developer Portal and copy its token
2. In Discord Developer Portal add bot to your server in Installation with administrator permissions
3. Go to https://aistudio.google.com/api-keys and create api key
4. Git clone project:
```
git clone https://github.com/atomixkl/Flaki
```
5. Download required libraries:
```
pip install discord.py openai python-dotenv
``` 
6. Create .env file and paste your bot token and Gemini api key:
```
DS_TOKEN="Your Discord bot token"
GMN_KEY="Your Gemini api key"
```
7. Launch it!:
```
python Flaki.py
```

(If you don't have any commands, you should reload Discord with Ctrl + R)


## How to configure bot on your server:

**1. Set your server timezone (needed for birthdays):**

* Use /set_timezone and enter your "Continent/Capital" for example: "Europe/Kyiv"

**2. Set channel for reports from members:**

* Use /set_reports_channel and select channel for moderators only

**3. Set channel where bot will send greetings to new members:**

* Use /set_greetings_channel and select channel

**4. Set channel where bot will send logs:**

* Use /set_logs_channel and select channel for moderators only


### Future features for bot:

**1. Counting game**

**2. Leveling system**

**3. Reminders**

### Flaki is built with Python programming language and requires some libraries to be installed:
```
discord.py openai python-dotenv
``` 
### Also its using built-in Python modules (no installation required):

*   json, zoneinfo, datetime, time, asyncio, os, random, re, urllib.parse



