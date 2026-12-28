import discord
from discord.ext import commands
from permissions import owner_only
from utils import embed

class Owner(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.hybrid_command(name='sync',description='Synchroniser les commandes Discord')
 @owner_only
 async def sync(self,ctx):
  guild=discord.Object(id=ctx.guild.id)
  self.bot.tree.copy_global_to(guild=guild)
  synced=await self.bot.tree.sync(guild=guild)
  await ctx.send(embed=embed('Synchronisation terminée',f'{len(synced)} commande(s) synchronisée(s).'))
 @commands.hybrid_command(name='shutdown',description='Arrêter StarLand')
 @owner_only
 async def shutdown(self,ctx):
  await ctx.send(embed=embed('Arrêt','StarLand va s’arrêter.'))
  await self.bot.close()
async def setup(bot): await bot.add_cog(Owner(bot))
