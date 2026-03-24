#!/usr/bin/env python3
"""
Discord Analytics Bot - CommunityPulse MVP
A simple bot that tracks message activity and generates reports.
"""

import discord
from discord.ext import commands
import json
from datetime import datetime
from collections import defaultdict
from pathlib import Path

# Simple in-memory analytics storage
message_stats = defaultdict(lambda: defaultdict(int))  # guild -> user -> count
hourly_activity = defaultdict(lambda: defaultdict(int))
DATA_FILE = "discord_analytics_data.json"


def load_data():
    """Load analytics data."""
    if Path(DATA_FILE).exists():
        try:
            with open(DATA_FILE) as f:
                data = json.load(f)
                for g, users in data.get("messages", {}).items():
                    for u, c in users.items():
                        message_stats[g][u] = c
                for g, hours in data.get("hourly", {}).items():
                    for h, c in hours.items():
                        hourly_activity[g][h] = c
        except Exception as e:
            print(f"Could not load data: {e}")


def save_data():
    """Save analytics data."""
    data = {
        "messages": dict(message_stats),
        "hourly": dict(hourly_activity)
    }
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)


# Discord bot setup
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    """Bot is ready."""
    load_data()
    print(f"🤖 Bot logged in as {bot.user}")
    print(f" Connected to {len(bot.guilds)} guilds")


@bot.event
async def on_message(message):
    """Track every message."""
    if message.author.bot:
        return
    
    guild_id = str(message.guild.id) if message.guild else "dm"
    user_id = str(message.author.id)
    hour = datetime.now().hour
    
    message_stats[guild_id][user_id] += 1
    hourly_activity[guild_id][str(hour)] += 1
    
    # Save every 10 messages
    if sum(message_stats[guild_id].values()) % 10 == 0:
        save_data()
    
    # Process commands
    await bot.process_commands(message)


@bot.command(name="stats")
async def stats(ctx):
    """Show basic stats."""
    guild_id = str(ctx.guild.id)
    if guild_id not in message_stats:
        await ctx.send("No data yet! Say something first.")
        return
    
    messages = message_stats[guild_id]
    total = sum(messages.values())
    top = sorted(messages.items(), key=lambda x: x[1], reverse=True)[:5]
    
    embed = discord.Embed(title=f"📊 {ctx.guild.name} Stats")
    embed.add_field(name="Messages", value=str(total))
    embed.add_field(name="Active Users", value=str(len(messages)))
    
    top_text = "\n".join([f"<@{uid}>: {cnt}" for uid, cnt in top])
    embed.add_field(name="Top Users", value=top_text, inline=False)
    
    await ctx.send(embed=embed)


@bot.command(name="report")
async def report(ctx):
    """Generate full report."""
    guild_id = str(ctx.guild.id)
    if guild_id not in message_stats:
        await ctx.send("No data yet!")
        return
    
    messages = message_stats[guild_id]
    total = sum(messages.values())
    top = sorted(messages.items(), key=lambda x: x[1], reverse=True)[:10]
    
    report_md = f"""# {ctx.guild.name} Report

Total: {total} messages from {len(messages)} users

## Top Users
"""
    for uid, cnt in top:
        report_md += f"- <@{uid}>: {cnt} messages\n"
    
    report_file = f"report_{ctx.guild.id}.md"
    with open(report_file, "w") as f:
        f.write(report_md)
    
    await ctx.send("📄 Report generated!", file=discord.File(report_file))


if __name__ == "__main__":
    import os
    import sys
    token = os.environ.get("DISCORD_BOT_TOKEN")
    if not token:
        print("Error: DISCORD_BOT_TOKEN environment variable not set")
        print("\nUsage: DISCORD_BOT_TOKEN=your_token python3 bot.py")
        print("Get token at: https://discord.com/developers/applications")
        sys.exit(1)
    bot.run(token)
