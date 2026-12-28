import re, discord
from discord.ext import commands
from utils import embed
from permissions import admin_only, mod_only

INVITE=re.compile(r'(discord\.gg/|discord(?:app)?\.com/invite/)',re.I)
URL=re.compile(r'https?://',re.I)
class AutoMod(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.Cog.listener()
 async def on_message(self,message):
  if not message.guild or message.author.bot: return
  member=message.author
  if any(r.id in (1586929514175537355,1586930063616516186) for r in getattr(member,'roles',[])): return
  invite=await self.bot.db.get_setting(message.guild.id,'antiinvite','0')=='1'
  links=await self.bot.db.get_setting(message.guild.id,'antilink','0')=='1'
  blocked=(invite and INVITE.search(message.content)) or (links and URL.search(message.content))
  if blocked:
   try: await message.delete()
   except discord.HTTPException: pass
   try: await message.channel.send(embed=embed('Message filtré',f'{member.mention}, les liens ne sont pas autorisés ici.'),delete_after=6)
   except discord.HTTPException: pass
 @commands.hybrid_command(name='antilink',description='Activer ou désactiver le filtre de liens')
 @admin_only
 async def antilink(self,ctx,enabled:bool):
  await self.bot.db.set_setting(ctx.guild.id,'antilink','1' if enabled else '0'); await ctx.send(embed=embed('Filtre de liens', 'Activé' if enabled else 'Désactivé'))
 @commands.hybrid_command(name='antiinvite',description='Activer ou désactiver le filtre d’invitations Discord')
 @admin_only
 async def antiinvite(self,ctx,enabled:bool):
  await self.bot.db.set_setting(ctx.guild.id,'antiinvite','1' if enabled else '0'); await ctx.send(embed=embed('Filtre d’invitations','Activé' if enabled else 'Désactivé'))
async def setup(bot): await bot.add_cog(AutoMod(bot))
