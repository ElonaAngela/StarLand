import discord
from discord.ext import commands
from utils import embed
from permissions import mod_only

class Suggestions(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.hybrid_command(name='suggestion',description='Proposer une idée au serveur')
 async def suggestion(self,ctx,*,idea:str):
  cid=await self.bot.db.get_setting(ctx.guild.id,'suggestions'); ch=ctx.guild.get_channel(int(cid)) if cid else None
  if not ch: return await ctx.send(embed=embed('Suggestions non configurées','Un administrateur doit définir le salon avec `/setchannel suggestions #salon`.'))
  sid=await self.bot.db.pool.fetchval('INSERT INTO suggestions(guild_id,user_id,message) VALUES($1,$2,$3) RETURNING id',ctx.guild.id,ctx.author.id,idea)
  e=embed(f'Suggestion #{sid}',idea); e.set_author(name=ctx.author.display_name,icon_url=ctx.author.display_avatar.url); e.add_field(name='Statut',value='En attente')
  msg=await ch.send(embed=e); await msg.add_reaction('👍'); await msg.add_reaction('👎')
  await self.bot.db.pool.execute('UPDATE suggestions SET message_id=$1 WHERE id=$2',msg.id,sid)
  await ctx.send(embed=embed('Suggestion envoyée',f'Merci ! Ta proposition est publiée dans {ch.mention}.'),ephemeral=True)
 @commands.hybrid_command(name='suggestionaccept',description='Accepter une suggestion par son numéro')
 @mod_only
 async def accept(self,ctx,suggestion_id:int): await self.set_status(ctx,suggestion_id,'accepted')
 @commands.hybrid_command(name='suggestiondeny',description='Refuser une suggestion par son numéro')
 @mod_only
 async def deny(self,ctx,suggestion_id:int): await self.set_status(ctx,suggestion_id,'denied')
 async def set_status(self,ctx,sid,status):
  row=await self.bot.db.pool.fetchrow('SELECT message_id FROM suggestions WHERE id=$1 AND guild_id=$2',sid,ctx.guild.id)
  if not row: return await ctx.send(embed=embed('Introuvable','Aucune suggestion avec cet identifiant.'))
  await self.bot.db.pool.execute('UPDATE suggestions SET status=$1 WHERE id=$2',status,sid)
  cid=await self.bot.db.get_setting(ctx.guild.id,'suggestions'); ch=ctx.guild.get_channel(int(cid)) if cid else None
  if ch and row['message_id']:
   try:
    msg=await ch.fetch_message(row['message_id']); e=msg.embeds[0]; e.set_field_at(0,name='Statut',value='Acceptée' if status=='accepted' else 'Refusée'); await msg.edit(embed=e)
   except (discord.HTTPException,IndexError): pass
  await ctx.send(embed=embed('Statut modifié',f'Suggestion `#{sid}` : {status}.'))
async def setup(bot): await bot.add_cog(Suggestions(bot))
