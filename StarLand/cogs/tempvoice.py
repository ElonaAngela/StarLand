import discord
from discord.ext import commands
from utils import embed
import config
from permissions import is_mod_member
from permissions import mod_only

class TempVoice(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.Cog.listener()
 async def on_ready(self):
  rows=await self.bot.db.pool.fetch('SELECT channel_id FROM temporary_voices')
  for row in rows:
   channel_id=row['channel_id']
   channel=self.bot.get_channel(channel_id)
   if channel is None:
    await self.bot.db.pool.execute('DELETE FROM temporary_voices WHERE channel_id=$1',channel_id)
   elif not channel.members:
    try: await channel.delete(reason='Nettoyage StarLand après redémarrage')
    except discord.HTTPException: pass
    await self.bot.db.pool.execute('DELETE FROM temporary_voices WHERE channel_id=$1',channel_id)
 @commands.Cog.listener()
 async def on_voice_state_update(self,member,before,after):
  if after.channel and before.channel!=after.channel:
   trigger=await self.bot.db.get_setting(member.guild.id,'voice_trigger',str(config.DEFAULT_VOICE_TRIGGER_ID))
   if trigger and after.channel.id==int(trigger):
    cat_id=await self.bot.db.get_setting(member.guild.id,'voice_category'); category=member.guild.get_channel(int(cat_id)) if cat_id else after.channel.category
    template=await self.bot.db.get_setting(member.guild.id,'voice_template','✦ {name}')
    name=template.replace('{name}',member.display_name)[:95]
    try:
     ch=await member.guild.create_voice_channel(name,category=category,reason='StarLand temporary voice')
     await self.bot.db.pool.execute('INSERT INTO temporary_voices(channel_id,guild_id,owner_id) VALUES($1,$2,$3)',ch.id,member.guild.id,member.id)
     await member.move_to(ch,reason='Création du vocal temporaire')
    except (discord.Forbidden,discord.HTTPException): pass
  for ch in (before.channel,):
   if ch:
    row=await self.bot.db.pool.fetchrow('SELECT channel_id FROM temporary_voices WHERE channel_id=$1',ch.id)
    if row and len(ch.members)==0:
     await self.bot.db.pool.execute('DELETE FROM temporary_voices WHERE channel_id=$1',ch.id)
     try: await ch.delete(reason='Vocal temporaire vide')
     except discord.NotFound: pass
 async def get_owned(self,ctx):
  ch=ctx.author.voice.channel if ctx.author.voice else None
  if not ch: await ctx.send(embed=embed('Vocal requis','Rejoins ton vocal temporaire.'),ephemeral=True); return None
  row=await self.bot.db.pool.fetchrow('SELECT owner_id FROM temporary_voices WHERE channel_id=$1',ch.id)
  if not row or (row['owner_id']!=ctx.author.id and not (isinstance(ctx.author,discord.Member) and is_mod_member(ctx.author))):
   await ctx.send(embed=embed('Accès refusé','Tu dois être propriétaire de ce vocal.'),ephemeral=True); return None
  return ch
 @commands.hybrid_command(name='voicename',description='Renommer ton vocal temporaire')
 async def voicename(self,ctx,*,name:str):
  ch=await self.get_owned(ctx)
  if ch:
   if len(name)>95: return await ctx.send(embed=embed('Nom trop long','95 caractères maximum.'))
   await ch.edit(name=name); await ctx.send(embed=embed('Nom modifié',name))
 @commands.hybrid_command(name='voicehide',description='Cacher ton vocal aux membres ordinaires')
 async def voicehide(self,ctx):
  ch=await self.get_owned(ctx)
  if ch:
   ow=ch.overwrites_for(ctx.guild.default_role); ow.view_channel=False; await ch.set_permissions(ctx.guild.default_role,overwrite=ow)
   for rid in (1586929514175537355,1586930063616516186):
    role=ctx.guild.get_role(rid)
    if role: await ch.set_permissions(role,view_channel=True,connect=True)
   await ctx.send(embed=embed('Vocal masqué','Les rôles staff conservent la visibilité.'))
 @commands.hybrid_command(name='voiceunhide',description='Rendre ton vocal visible')
 async def voiceunhide(self,ctx):
  ch=await self.get_owned(ctx)
  if ch:
   ow=ch.overwrites_for(ctx.guild.default_role); ow.view_channel=True; await ch.set_permissions(ctx.guild.default_role,overwrite=ow); await ctx.send(embed=embed('Vocal visible','Le vocal est de nouveau visible.'))
 @commands.hybrid_command(name='voicelimit',description='Définir la limite de membres (0 = illimité)')
 async def voicelimit(self,ctx,limit:discord.app_commands.Range[int,0,99]):
  ch=await self.get_owned(ctx)
  if ch: await ch.edit(user_limit=limit); await ctx.send(embed=embed('Limite modifiée',str(limit or 'Illimitée')))
 @commands.hybrid_command(name='voicelock',description='Verrouiller ton vocal')
 async def voicelock(self,ctx):
  ch=await self.get_owned(ctx)
  if ch:
   ow=ch.overwrites_for(ctx.guild.default_role); ow.connect=False; await ch.set_permissions(ctx.guild.default_role,overwrite=ow); await ctx.send(embed=embed('Vocal verrouillé','Les nouveaux membres ne peuvent plus entrer.'))
 @commands.hybrid_command(name='voiceunlock',description='Déverrouiller ton vocal')
 async def voiceunlock(self,ctx):
  ch=await self.get_owned(ctx)
  if ch:
   ow=ch.overwrites_for(ctx.guild.default_role); ow.connect=True; await ch.set_permissions(ctx.guild.default_role,overwrite=ow); await ctx.send(embed=embed('Vocal déverrouillé','Les membres autorisés peuvent entrer.'))
 @commands.hybrid_command(name='voicekick',description='Expulser un membre de ton vocal')
 async def voicekick(self,ctx,member:discord.Member):
  ch=await self.get_owned(ctx)
  if ch and member.voice and member.voice.channel==ch: await member.move_to(None); await ctx.send(embed=embed('Membre expulsé',member.mention))
 @commands.hybrid_command(name='voiceallow',description='Autoriser un membre à rejoindre ton vocal')
 async def voiceallow(self,ctx,member:discord.Member):
  ch=await self.get_owned(ctx)
  if ch: await ch.set_permissions(member,view_channel=True,connect=True); await ctx.send(embed=embed('Accès autorisé',member.mention))
 @commands.hybrid_command(name='voicedeny',description='Interdire l’accès à un membre')
 async def voicedeny(self,ctx,member:discord.Member):
  ch=await self.get_owned(ctx)
  if ch:
   if member.voice and member.voice.channel==ch: await member.move_to(None)
   await ch.set_permissions(member,view_channel=False,connect=False); await ctx.send(embed=embed('Accès refusé',member.mention))
 @commands.hybrid_command(name='voiceinfo',description='Voir les informations du vocal')
 async def voiceinfo(self,ctx):
  ch=ctx.author.voice.channel if ctx.author.voice else None
  if not ch: return await ctx.send(embed=embed('Vocal requis','Rejoins un vocal temporaire.'))
  row=await self.bot.db.pool.fetchrow('SELECT owner_id FROM temporary_voices WHERE channel_id=$1',ch.id)
  if not row: return await ctx.send(embed=embed('Vocal classique','Ce salon n’est pas temporaire.'))
  await ctx.send(embed=embed('Informations vocales',f'Propriétaire : <@{row["owner_id"]}>\nMembres : `{len(ch.members)}`\nLimite : `{ch.user_limit or "Illimitée"}`'))
async def setup(bot): await bot.add_cog(TempVoice(bot))
