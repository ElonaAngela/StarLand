import discord
from discord.ext import commands
from utils import embed
from permissions import mod_only

class Tickets(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.hybrid_command(name='ticket',description='Ouvrir un ticket privé avec le staff')
 async def ticket(self,ctx,*,reason:str='Aucune précision'):
  existing=await self.bot.db.pool.fetchrow('SELECT channel_id FROM tickets WHERE guild_id=$1 AND opener_id=$2',ctx.guild.id,ctx.author.id)
  if existing and ctx.guild.get_channel(existing['channel_id']): return await ctx.send(embed=embed('Ticket existant',f'<#{existing["channel_id"]}>'))
  catid=await self.bot.db.get_setting(ctx.guild.id,'tickets'); category=ctx.guild.get_channel(int(catid)) if catid else None
  overwrites={ctx.guild.default_role:discord.PermissionOverwrite(view_channel=False),ctx.author:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)}
  for rid in (1586929514175537355,1586930063616516186):
   role=ctx.guild.get_role(rid)
   if role: overwrites[role]=discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)
  ch=await ctx.guild.create_text_channel(f'ticket-{ctx.author.name}'.lower()[:90],category=category,overwrites=overwrites)
  await self.bot.db.pool.execute('INSERT INTO tickets(channel_id,guild_id,opener_id) VALUES($1,$2,$3)',ch.id,ctx.guild.id,ctx.author.id)
  await ch.send(embed=embed('Ticket ouvert',f'{ctx.author.mention} · Motif : {reason}\nLe staff pourra te répondre ici.'))
  await ctx.send(embed=embed('Ticket créé',ch.mention),ephemeral=True)
 @commands.hybrid_command(name='claim',description='Prendre en charge un ticket')
 @mod_only
 async def claim(self,ctx):
  row=await self.bot.db.pool.fetchrow('SELECT channel_id FROM tickets WHERE channel_id=$1',ctx.channel.id)
  if not row: return await ctx.send(embed=embed('Pas un ticket','Cette commande doit être utilisée dans un ticket.'))
  await self.bot.db.pool.execute('UPDATE tickets SET claimed_by=$1 WHERE channel_id=$2',ctx.author.id,ctx.channel.id); await ctx.send(embed=embed('Ticket pris en charge',ctx.author.mention))
 @commands.hybrid_command(name='close',description='Fermer et supprimer un ticket')
 async def close(self,ctx):
  row=await self.bot.db.pool.fetchrow('SELECT opener_id FROM tickets WHERE channel_id=$1',ctx.channel.id)
  if not row: return await ctx.send(embed=embed('Pas un ticket','Cette commande doit être utilisée dans un ticket.'))
  if ctx.author.id!=row['opener_id'] and not (isinstance(ctx.author,discord.Member) and any(r.id in (1586929514175537355,1586930063616516186) for r in ctx.author.roles)): return await ctx.send(embed=embed('Accès refusé','Seul l’auteur ou le staff peut fermer ce ticket.'))
  await self.bot.db.pool.execute('DELETE FROM tickets WHERE channel_id=$1',ctx.channel.id); await ctx.send(embed=embed('Fermeture','Ce ticket va être supprimé.'),delete_after=5); await ctx.channel.delete(delay=5,reason='Ticket fermé')
async def setup(bot): await bot.add_cog(Tickets(bot))
