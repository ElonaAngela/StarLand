import discord
from discord.ext import commands
from utils import embed
from permissions import admin_only, owner_only

CHANNEL_KEYS={'welcome':'Salons d’arrivée','modlog':'Logs de modération','levels':'Annonces de niveaux','suggestions':'Suggestions','tickets':'Catégorie des tickets','voice_category':'Catégorie vocale temporaire','twitch':'Notifications Twitch','announcements':'Annonces générales'}
class Setup(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.hybrid_command(name='setup',description='Afficher la configuration de StarLand')
 @admin_only
 async def setup_panel(self,ctx):
  e=embed('Configuration du serveur','Configure les destinations avec `/setchannel` ou `*setchannel`. Aucun message de départ n’est envoyé.')
  for key,label in CHANNEL_KEYS.items():
   val=await self.bot.db.get_setting(ctx.guild.id,key)
   e.add_field(name=label,value=f'<#{val}>' if val else 'Non configuré',inline=True)
  trigger=await self.bot.db.get_setting(ctx.guild.id,'voice_trigger')
  e.add_field(name='Déclencheur vocal',value=f'<#{trigger}>' if trigger else 'Non configuré',inline=True)
  await ctx.send(embed=e)
 @commands.hybrid_command(name='setchannel',description='Définir un salon ou une catégorie pour un système')
 @admin_only
 async def setchannel(self,ctx,system:str,channel:discord.TextChannel):
  if system not in CHANNEL_KEYS: return await ctx.send(embed=embed('Système inconnu','Valeurs : '+', '.join(CHANNEL_KEYS)),ephemeral=True)
  if system in ('tickets','voice_category'): return await ctx.send(embed=embed('Configuration séparée','Utilise `/setticketcategory` ou `/setvoicecategory` pour choisir une catégorie.'),ephemeral=True)
  await self.bot.db.set_setting(ctx.guild.id,system,channel.id)
  await ctx.send(embed=embed('Configuration enregistrée',f'{CHANNEL_KEYS[system]} : {channel.mention}'))
 @commands.hybrid_command(name='setticketcategory',description='Définir la catégorie des tickets')
 @admin_only
 async def setticketcategory(self,ctx,category:discord.CategoryChannel):
  await self.bot.db.set_setting(ctx.guild.id,'tickets',category.id); await ctx.send(embed=embed('Catégorie des tickets',category.name))
 @commands.hybrid_command(name='setautorole',description='Définir le rôle donné automatiquement aux nouveaux membres')
 @admin_only
 async def setautorole(self,ctx,role:discord.Role=None):
  if role: await self.bot.db.set_setting(ctx.guild.id,'autorole',role.id)
  else: await self.bot.db.set_setting(ctx.guild.id,'autorole','')
  await ctx.send(embed=embed('Rôle automatique',f'Rôle : {role.mention if role else "désactivé"}'))
 @commands.Cog.listener()
 async def on_member_join(self,member):
  role_id=await self.bot.db.get_setting(member.guild.id,'autorole')
  if role_id:
   role=member.guild.get_role(int(role_id))
   if role:
    try: await member.add_roles(role,reason='Rôle automatique StarLand')
    except discord.HTTPException: pass
  channel_id=await self.bot.db.get_setting(member.guild.id,'welcome')
  channel=member.guild.get_channel(int(channel_id)) if channel_id else None
  if channel:
   await channel.send(embed=embed('Bienvenue !',f'☾ Bienvenue {member.mention} dans **{member.guild.name}** !\nInstalle-toi confortablement.'))
 @commands.hybrid_command(name='setvoicecreate',description='Définir le salon qui crée les vocaux temporaires')
 @admin_only
 async def setvoicecreate(self,ctx,channel:discord.VoiceChannel):
  await self.bot.db.set_setting(ctx.guild.id,'voice_trigger',channel.id); await ctx.send(embed=embed('Déclencheur vocal',f'{channel.mention}'))
 @commands.hybrid_command(name='setvoicecategory',description='Définir la catégorie des vocaux temporaires')
 @admin_only
 async def setvoicecategory(self,ctx,category:discord.CategoryChannel):
  await self.bot.db.set_setting(ctx.guild.id,'voice_category',category.id); await ctx.send(embed=embed('Catégorie vocale',category.name))
 @commands.hybrid_command(name='voiceconfig',description='Afficher la configuration vocale')
 @admin_only
 async def voiceconfig(self,ctx):
  a=await self.bot.db.get_setting(ctx.guild.id,'voice_trigger'); b=await self.bot.db.get_setting(ctx.guild.id,'voice_category')
  await ctx.send(embed=embed('Configuration vocale',f'Déclencheur : {f"<#{a}>" if a else "Non défini"}\nCatégorie : {f"<#{b}>" if b else "Non définie"}'))
 @commands.hybrid_command(name='voicetemplate',description='Définir le nom par défaut des vocaux')
 @admin_only
 async def voicetemplate(self,ctx,*,template:str):
  if len(template)>90: return await ctx.send(embed=embed('Nom trop long','Maximum 90 caractères.'))
  await self.bot.db.set_setting(ctx.guild.id,'voice_template',template); await ctx.send(embed=embed('Modèle enregistré',template))
async def setup(bot): await bot.add_cog(Setup(bot))
