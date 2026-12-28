import discord, platform
from discord.ext import commands
from utils import embed
from permissions import admin_only

class General(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.hybrid_command(name='help',description='Afficher les commandes StarLand')
 async def help(self,ctx):
  e=embed('Centre de commandes','Les commandes sont disponibles en slash et avec le préfixe `*`.')
  for title,desc in [('Général','`/help` · `/ping` · `/botinfo` · `/serverinfo` · `/userinfo` · `/avatar` · `/suggestion`'),('Modération','`/warn` · `/warnings` · `/timeout` · `/kick` · `/ban` · `/purge` · `/lock` · `/unlock`'),('Vocal temporaire','`/voicename` · `/voicehide` · `/voiceunhide` · `/voicelimit` · `/voicelock` · `/voiceunlock` · `/voicekick` · `/voiceallow` · `/voicedeny` · `/voiceinfo`'),('Progression','`/rank` · `/leaderboard` · `/levelconfig`'),('Économie','`/balance` · `/daily` · `/weekly` · `/work` · `/pay` · `/shop` · `/buy` · `/inventory`'),('Communauté','`/ticket` · `/close` · `/claim` · `/suggestion`'),('Configuration','`/setup` · `/setchannel` · `/setvoicecreate` · `/setvoicecategory`')]: e.add_field(name=f'✦ {title}',value=desc,inline=False)
  await ctx.send(embed=e)
 @commands.hybrid_command(name='ping',description='Voir la latence du bot')
 async def ping(self,ctx): await ctx.send(embed=embed('Pong',f'Latence : `{round(self.bot.latency*1000)} ms`'))
 @commands.hybrid_command(name='botinfo',description='Informations sur StarLand')
 async def botinfo(self,ctx):
  e=embed('À propos',f'Version communautaire StarLand\nPython `{platform.python_version()}` · discord.py `{discord.__version__}`\nServeurs : `{len(self.bot.guilds)}`')
  await ctx.send(embed=e)
 @commands.hybrid_command(name='serverinfo',description='Informations sur le serveur')
 @commands.guild_only()
 async def serverinfo(self,ctx):
  g=ctx.guild; e=embed(g.name,f'Membres : `{g.member_count}`\nSalons : `{len(g.channels)}`\nRôles : `{len(g.roles)}`\nCréé le : <t:{int(g.created_at.timestamp())}:D>')
  if g.icon: e.set_thumbnail(url=g.icon.url)
  await ctx.send(embed=e)
 @commands.hybrid_command(name='userinfo',description='Informations sur un membre')
 @commands.guild_only()
 async def userinfo(self,ctx,member:discord.Member=None):
  m=member or ctx.author; e=embed(f'Profil de {m.display_name}',f'Compte créé : <t:{int(m.created_at.timestamp())}:D>\nArrivée : <t:{int(m.joined_at.timestamp())}:D>\nID : `{m.id}`')
  e.set_thumbnail(url=m.display_avatar.url); await ctx.send(embed=e)
 @commands.hybrid_command(name='avatar',description='Afficher l’avatar d’un membre')
 async def avatar(self,ctx,member:discord.Member=None):
  m=member or ctx.author; e=embed(f'Avatar de {m.display_name}'); e.set_image(url=m.display_avatar.url); await ctx.send(embed=e)
 @commands.hybrid_command(name='announce',description='Publier une annonce dans un salon')
 @admin_only
 async def announce(self,ctx,channel:discord.TextChannel,*,message:str):
  await channel.send(embed=embed('Annonce',message)); await ctx.send(embed=embed('Annonce publiée',channel.mention))
 @commands.hybrid_command(name='poll',description='Créer un sondage simple')
 async def poll(self,ctx,*,question:str):
  e=embed('Sondage',question); msg=await ctx.send(embed=e); await msg.add_reaction('👍'); await msg.add_reaction('👎')
 @commands.hybrid_command(name='report',description='Signaler un problème au staff')
 async def report(self,ctx,member:discord.Member,*,reason:str):
  cid=await self.bot.db.get_setting(ctx.guild.id,'modlog'); ch=ctx.guild.get_channel(int(cid)) if cid else None
  if not ch: return await ctx.send(embed=embed('Signalement indisponible','Le salon de logs n’est pas configuré.'),ephemeral=True)
  await ch.send(embed=embed('Signalement',f'Auteur : {ctx.author.mention}\nMembre : {member.mention}\nMotif : {reason}'))
  await ctx.send(embed=embed('Signalement transmis','Le staff a été prévenu.'),ephemeral=True)
 @commands.hybrid_command(name='say',description='Envoyer un message en tant que bot')
 @admin_only
 async def say(self,ctx,*,message:str): await ctx.send(message)
async def setup(bot): await bot.add_cog(General(bot))
