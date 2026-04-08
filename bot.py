import discord
from discord.ext import commands, tasks
import json
from datetime import datetime
import pytz

import os 
TOKEN = os.getenv("TOKEN")
REPORT_CHANNEL = "daily-uploads"
TRACK_CHANNELS = ["women", "desi-randi", "desi-nsfw"]

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

try:
    with open("data.json", "r") as f:
        media_count = json.load(f)
except:
    media_count = {}

def save_data():
    with open("data.json", "w") as f:
        json.dump(media_count, f)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    daily_report.start()

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.channel.name in TRACK_CHANNELS:
        if message.attachments:
            ch = message.channel.name
            media_count[ch] = media_count.get(ch, 0) + len(message.attachments)
            save_data()

    await bot.process_commands(message)

@tasks.loop(minutes=1)
async def daily_report():
    tz = pytz.timezone("Asia/Kolkata")
    now = datetime.now(tz)

    if now.hour == 0 and now.minute == 0:
        for guild in bot.guilds:
            channel = discord.utils.get(guild.text_channels, name=REPORT_CHANNEL)

            if channel:
                embed = discord.Embed(
                    title="📊 Daily Media Report",
                    color=discord.Color.blue()
                )

                for ch, count in media_count.items():
                    embed.add_field(name=f"#{ch}", value=f"{count} uploads", inline=False)

                await channel.send("@everyone", embed=embed)

        media_count.clear()
        save_data()

bot.run(TOKEN)
