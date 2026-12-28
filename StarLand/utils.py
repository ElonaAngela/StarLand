import discord, math
import config

def embed(title: str, description: str = "", color: int = config.PURPLE):
    e=discord.Embed(title=f"✦ {title}", description=description, color=color)
    e.set_footer(text="☾ StarLand · une petite constellation pour ton serveur")
    return e

def xp_needed(level: int) -> int: return 100 + level * 50

def level_for_xp(xp: int):
    level=0
    while xp >= xp_needed(level): xp -= xp_needed(level); level += 1
    return level, xp
