import discord, io
from discord.ext import commands
from utils import embed
from permissions import admin_only

class Expressions(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.hybrid_command(name='emotecreate',description='Créer une emote depuis une image jointe')
 @admin_only
 async def emotecreate(self,ctx,name:str,image:discord.Attachment):
  if not image.content_type or not image.content_type.startswith('image/'): return await ctx.send(embed=embed('Image invalide','Joins un fichier image.'))
  try:
   emoji=await ctx.guild.create_custom_emoji(name=name,image=await image.read(),reason=f'Créé par {ctx.author}')
   await ctx.send(embed=embed('Emote créée',f'{emoji} · `{emoji.name}`'))
  except discord.HTTPException as exc: await ctx.send(embed=embed('Création impossible',f'Discord a refusé la création : `{exc}`'))
 @commands.hybrid_command(name='stickercreate',description='Créer un sticker depuis une image jointe')
 @admin_only
 async def stickercreate(self,ctx,name:str,description:str,emoji:str,image:discord.Attachment):
  if not image.content_type or not image.content_type.startswith('image/'): return await ctx.send(embed=embed('Image invalide','Joins un fichier image.'))
  try:
   sticker=await ctx.guild.create_sticker(name=name,description=description,emoji=emoji,file=discord.File(fp=io.BytesIO(await image.read()),filename=image.filename),reason=f'Créé par {ctx.author}')
   await ctx.send(embed=embed('Sticker créé',f'{sticker.name}'))
  except discord.HTTPException as exc: await ctx.send(embed=embed('Création impossible',f'Discord a refusé la création : `{exc}`'))
 @commands.hybrid_command(name='emotelist',description='Lister les emotes du serveur')
 async def emotelist(self,ctx):
  names=' '.join(str(e) for e in ctx.guild.emojis) or 'Aucune emote.'
  await ctx.send(embed=embed('Emotes du serveur',names[:4000]))
 @commands.hybrid_command(name='stickerlist',description='Lister les stickers du serveur')
 async def stickerlist(self,ctx):
  names='\n'.join(f'• {s.name}' for s in ctx.guild.stickers) or 'Aucun sticker.'
  await ctx.send(embed=embed('Stickers du serveur',names[:4000]))
async def setup(bot): await bot.add_cog(Expressions(bot))
