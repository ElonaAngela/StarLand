import discord
from discord.ext import commands
import config

def is_owner_id(user_id: int) -> bool:
    return user_id == config.OWNER_ID

def is_admin_member(member: discord.Member) -> bool:
    return is_owner_id(member.id) or any(r.id == config.ADMIN_ROLE_ID for r in member.roles)

def is_mod_member(member: discord.Member) -> bool:
    return is_admin_member(member) or any(r.id == config.MOD_ROLE_ID for r in member.roles)

async def owner_check(ctx: commands.Context) -> bool:
    return is_owner_id(ctx.author.id)

async def admin_check(ctx: commands.Context) -> bool:
    return isinstance(ctx.author, discord.Member) and is_admin_member(ctx.author)

async def mod_check(ctx: commands.Context) -> bool:
    return isinstance(ctx.author, discord.Member) and is_mod_member(ctx.author)

owner_only = commands.check(owner_check)
admin_only = commands.check(admin_check)
mod_only = commands.check(mod_check)
