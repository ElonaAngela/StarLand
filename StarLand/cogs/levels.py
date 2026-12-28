import random, discord
from discord.ext import commands
from utils import embed, xp_needed, level_for_xp
from permissions import admin_only

class Levels(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @commands.Cog.listener()
 async def on_message(self,message):
  if message.author.bot or not message.guild: return
  row=await self.bot.db.pool.fetchrow('SELECT xp,level,last_xp_at FROM member_levels WHERE guild_id=$1 AND user_id=$2',message.guild.id,message.author.id)
  now=discord.utils.utcnow().timestamp()
  if row and now-row['last_xp_at']<60: return
  xp=(row['xp'] if row else 0)+random.randint(12,20); old=row['level'] if row else 0; level,_=level_for_xp(xp)
  await self.bot.db.pool.execute('INSERT INTO member_levels(guild_id,user_id,xp,level,last_xp_at) VALUES($1,$2,$3,$4,$5) ON CONFLICT(guild_id,user_id) DO UPDATE SET xp=$3,level=$4,last_xp_at=$5',message.guild.id,message.author.id,xp,level,now)
  if level>old:
   cid=await self.bot.db.get_setting(message.guild.id,'levels'); ch=message.guild.get_channel(int(cid)) if cid else message.channel
   await ch.send(embed=embed('Nouveau niveau',f'♡ {message.author.mention} passe au niveau **{level}** !'))
 @commands.hybrid_command(name='rank',description='Voir ton niveau')
 async def rank(self,ctx,member:discord.Member=None):
  m=member or ctx.author; r=await self.bot.db.pool.fetchrow('SELECT xp,level FROM member_levels WHERE guild_id=$1 AND user_id=$2',ctx.guild.id,m.id)
  xp=r['xp'] if r else 0; level,progress=level_for_xp(xp)
  await ctx.send(embed=embed(f'Niveau de {m.display_name}',f'Niveau : **{level}**\nProgression : `{progress}/{xp_needed(level)} XP`\nXP total : `{xp}`'))
 @commands.hybrid_command(name='leaderboard',description='Classement des niveaux')
 async def leaderboard(self,ctx):
  rows=await self.bot.db.pool.fetch('SELECT user_id,level,xp FROM member_levels WHERE guild_id=$1 ORDER BY level DESC,xp DESC LIMIT 10',ctx.guild.id)
  desc='\n'.join(f'**{i}.** <@{r["user_id"]}> · niveau {r["level"]} ({r["xp"]} XP)' for i,r in enumerate(rows,1)) or 'Pas encore de classement.'
  await ctx.send(embed=embed('Classement des étoiles',desc))
 @commands.hybrid_command(name='levelconfig',description='Configurer les annonces de niveau')
 @admin_only
 async def levelconfig(self,ctx,channel:discord.TextChannel=None):
  if channel: await self.bot.db.set_setting(ctx.guild.id,'levels',channel.id)
  cid=await self.bot.db.get_setting(ctx.guild.id,'levels'); await ctx.send(embed=embed('Configuration niveaux',f'Salon : {f"<#{cid}>" if cid else "salon actuel par défaut"}'))
async def setup(bot): await bot.add_cog(Levels(bot))
