import discord
from datetime import timedelta
from discord.ext import commands
from utils import embed
from permissions import mod_only, admin_only

class Moderation(commands.Cog):
 def __init__(self,bot): self.bot=bot
 async def record(self,guild,user,moderator,action,reason):
  return await self.bot.db.pool.fetchval('INSERT INTO moderation_cases(guild_id,user_id,moderator_id,action,reason) VALUES($1,$2,$3,$4,$5) RETURNING id',guild.id,user.id,moderator.id,action,reason)
 async def log(self,guild,title,desc):
  cid=await self.bot.db.get_setting(guild.id,'modlog')
  ch=guild.get_channel(int(cid)) if cid else None
  if ch:
   try: await ch.send(embed=embed(title,desc))
   except discord.HTTPException: pass
 @commands.hybrid_command(name='warn',description='Avertir un membre')
 @mod_only
 async def warn(self,ctx,member:discord.Member,*,reason:str='Aucune raison fournie'):
  if member.top_role>=ctx.author.top_role and ctx.author.id!=ctx.guild.owner_id: return await ctx.send(embed=embed('Hiérarchie','Tu ne peux pas sanctionner ce membre.'))
  case=await self.record(ctx.guild,member,ctx.author,'warn',reason); await ctx.send(embed=embed('Avertissement',f'{member.mention} · dossier `#{case}`\nMotif : {reason}'))
  await self.log(ctx.guild,'Avertissement',f'{member} (`{member.id}`) · par {ctx.author.mention}\n{reason}')
 @commands.hybrid_command(name='warnings',description='Voir les avertissements récents')
 @mod_only
 async def warnings(self,ctx,member:discord.Member):
  rows=await self.bot.db.pool.fetch("SELECT id,action,reason,created_at FROM moderation_cases WHERE guild_id=$1 AND user_id=$2 ORDER BY id DESC LIMIT 15",ctx.guild.id,member.id)
  desc='\n'.join(f'`#{r["id"]}` **{r["action"]}** · {r["reason"] or "—"}' for r in rows) or 'Aucun dossier.'
  await ctx.send(embed=embed(f'Dossiers de {member}',desc))
 @commands.hybrid_command(name='clearwarns',description='Effacer les avertissements enregistrés d’un membre')
 @mod_only
 async def clearwarns(self,ctx,member:discord.Member):
  result=await self.bot.db.pool.execute("DELETE FROM moderation_cases WHERE guild_id=$1 AND user_id=$2 AND action='warn'",ctx.guild.id,member.id)
  await ctx.send(embed=embed('Avertissements effacés',f'Les avertissements de {member.mention} ont été supprimés.'))
 @commands.hybrid_command(name='timeout',description='Mettre un membre en timeout (minutes)')
 @mod_only
 async def timeout(self,ctx,member:discord.Member,minutes:discord.app_commands.Range[int,1,40320],*,reason:str='Aucune raison fournie'):
  await member.timeout(discord.utils.utcnow()+timedelta(minutes=minutes),reason=reason)
  case=await self.record(ctx.guild,member,ctx.author,'timeout',reason); await ctx.send(embed=embed('Timeout',f'{member.mention} · {minutes} min · dossier `#{case}`'))
 @commands.hybrid_command(name='untimeout',description='Retirer le timeout')
 @mod_only
 async def untimeout(self,ctx,member:discord.Member):
  await member.timeout(None,reason=f'Par {ctx.author}'); await ctx.send(embed=embed('Timeout retiré',member.mention))
 @commands.hybrid_command(name='kick',description='Expulser un membre')
 @mod_only
 async def kick(self,ctx,member:discord.Member,*,reason:str='Aucune raison fournie'):
  await member.kick(reason=reason); await self.record(ctx.guild,member,ctx.author,'kick',reason); await ctx.send(embed=embed('Expulsion',f'{member} a été expulsé.'))
 @commands.hybrid_command(name='ban',description='Bannir un membre')
 @mod_only
 async def ban(self,ctx,member:discord.Member,*,reason:str='Aucune raison fournie'):
  await member.ban(reason=reason); await self.record(ctx.guild,member,ctx.author,'ban',reason); await ctx.send(embed=embed('Bannissement',f'{member} a été banni.'))
 @commands.hybrid_command(name='unban',description='Débannir avec un identifiant utilisateur')
 @mod_only
 async def unban(self,ctx,user_id:int,*,reason:str='Aucune raison fournie'):
  user=await self.bot.fetch_user(user_id); await ctx.guild.unban(user,reason=reason); await ctx.send(embed=embed('Débannissement',str(user)))
 @commands.hybrid_command(name='purge',description='Supprimer plusieurs messages')
 @mod_only
 async def purge(self,ctx,amount:discord.app_commands.Range[int,1,100]):
  if ctx.interaction: await ctx.interaction.response.defer(ephemeral=True)
  deleted=await ctx.channel.purge(limit=amount+1)
  msg=f'{len(deleted)-1} message(s) supprimé(s).'
  if ctx.interaction: await ctx.interaction.followup.send(embed=embed('Nettoyage',msg),ephemeral=True)
  else: await ctx.send(embed=embed('Nettoyage',msg),delete_after=6)
 @commands.hybrid_command(name='slowmode',description='Définir le mode lent en secondes')
 @mod_only
 async def slowmode(self,ctx,seconds:discord.app_commands.Range[int,0,21600]):
  await ctx.channel.edit(slowmode_delay=seconds); await ctx.send(embed=embed('Mode lent',f'{seconds} seconde(s).'))
 @commands.hybrid_command(name='lock',description='Verrouiller le salon actuel')
 @mod_only
 async def lock(self,ctx):
  ow=ctx.channel.overwrites_for(ctx.guild.default_role); ow.send_messages=False; await ctx.channel.set_permissions(ctx.guild.default_role,overwrite=ow); await ctx.send(embed=embed('Salon verrouillé','Seul le staff peut écrire selon ses permissions.'))
 @commands.hybrid_command(name='unlock',description='Déverrouiller le salon actuel')
 @mod_only
 async def unlock(self,ctx):
  ow=ctx.channel.overwrites_for(ctx.guild.default_role); ow.send_messages=None; await ctx.channel.set_permissions(ctx.guild.default_role,overwrite=ow); await ctx.send(embed=embed('Salon déverrouillé','Les permissions par défaut sont restaurées.'))
async def setup(bot): await bot.add_cog(Moderation(bot))
