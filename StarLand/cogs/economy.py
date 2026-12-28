import random, datetime, discord
from discord.ext import commands
from utils import embed
from permissions import admin_only

class Economy(commands.Cog):
 def __init__(self,bot): self.bot=bot
 async def balance(self,g,u):
  return await self.bot.db.pool.fetchrow('SELECT balance,last_daily,last_weekly FROM star_balances WHERE guild_id=$1 AND user_id=$2',g,u)
 async def change(self,g,u,delta):
  await self.bot.db.pool.execute('INSERT INTO star_balances(guild_id,user_id,balance) VALUES($1,$2,GREATEST(0,$3)) ON CONFLICT(guild_id,user_id) DO UPDATE SET balance=GREATEST(0,star_balances.balance+$3)',g,u,delta)
 @commands.hybrid_command(name='balance',description='Voir ton solde en Étoiles')
 async def bal(self,ctx,member:discord.Member=None):
  m=member or ctx.author; r=await self.balance(ctx.guild.id,m.id); await ctx.send(embed=embed('Porte-monnaie',f'{m.mention} possède **{r["balance"] if r else 0} Étoiles ✦**'))
 @commands.hybrid_command(name='daily',description='Récupérer ta récompense quotidienne')
 async def daily(self,ctx):
  r=await self.balance(ctx.guild.id,ctx.author.id); today=datetime.date.today()
  if r and r['last_daily']==today: return await ctx.send(embed=embed('Déjà récupéré','Ta récompense quotidienne est déjà prise.'))
  amount=random.randint(80,130)
  await self.bot.db.pool.execute('INSERT INTO star_balances(guild_id,user_id,balance,last_daily) VALUES($1,$2,$3,$4) ON CONFLICT(guild_id,user_id) DO UPDATE SET balance=star_balances.balance+$3,last_daily=$4',ctx.guild.id,ctx.author.id,amount,today)
  await ctx.send(embed=embed('Récompense quotidienne',f'+**{amount} Étoiles ✦**'))
 @commands.hybrid_command(name='weekly',description='Récupérer ta récompense hebdomadaire')
 async def weekly(self,ctx):
  r=await self.balance(ctx.guild.id,ctx.author.id); today=datetime.date.today()
  if r and r['last_weekly'] and (today-r['last_weekly']).days<7: return await ctx.send(embed=embed('Patience','Ta récompense hebdomadaire n’est pas encore disponible.'))
  amount=500; await self.bot.db.pool.execute('INSERT INTO star_balances(guild_id,user_id,balance,last_weekly) VALUES($1,$2,$3,$4) ON CONFLICT(guild_id,user_id) DO UPDATE SET balance=star_balances.balance+$3,last_weekly=$4',ctx.guild.id,ctx.author.id,amount,today)
  await ctx.send(embed=embed('Récompense hebdomadaire',f'+**{amount} Étoiles ✦**'))
 @commands.hybrid_command(name='work',description='Effectuer une petite mission')
 @commands.cooldown(1,1800,commands.BucketType.user)
 async def work(self,ctx):
  amount=random.randint(25,75); await self.change(ctx.guild.id,ctx.author.id,amount); await ctx.send(embed=embed('Mission terminée',f'Tu gagnes **{amount} Étoiles ✦**.'))
 @commands.hybrid_command(name='pay',description='Envoyer des Étoiles à un membre')
 async def pay(self,ctx,member:discord.Member,amount:discord.app_commands.Range[int,1,100000]):
  if member.bot or member.id==ctx.author.id: return await ctx.send(embed=embed('Transaction impossible','Choisis un autre membre.'))
  async with self.bot.db.pool.acquire() as c:
   async with c.transaction():
    row=await c.fetchrow('SELECT balance FROM star_balances WHERE guild_id=$1 AND user_id=$2 FOR UPDATE',ctx.guild.id,ctx.author.id)
    if not row or row['balance']<amount: return await ctx.send(embed=embed('Solde insuffisant','Tu ne possèdes pas assez d’Étoiles.'))
    await c.execute('UPDATE star_balances SET balance=balance-$3 WHERE guild_id=$1 AND user_id=$2',ctx.guild.id,ctx.author.id,amount)
    await c.execute('INSERT INTO star_balances(guild_id,user_id,balance) VALUES($1,$2,$3) ON CONFLICT(guild_id,user_id) DO UPDATE SET balance=star_balances.balance+$3',ctx.guild.id,member.id,amount)
  await ctx.send(embed=embed('Transfert effectué',f'{ctx.author.mention} → {member.mention} : **{amount} Étoiles ✦**'))
 @commands.hybrid_command(name='shop',description='Voir la boutique virtuelle')
 async def shop(self,ctx): await ctx.send(embed=embed('Boutique',"La boutique d'objets personnalisés sera définie par le staff. Les Étoiles sont virtuelles et n'ont aucune valeur réelle."))
 @commands.hybrid_command(name='buy',description='Acheter un objet virtuel configuré')
 async def buy(self,ctx,*,item:str): await ctx.send(embed=embed('Boutique',f"Aucun objet nommé `{item}` n’est actuellement configuré."))
 @commands.hybrid_command(name='inventory',description='Voir ton inventaire')
 async def inventory(self,ctx): await ctx.send(embed=embed('Inventaire','Ton inventaire est vide.'))
 @commands.hybrid_command(name='addmoney',description='Ajouter des Étoiles à un membre')
 @admin_only
 async def addmoney(self,ctx,member:discord.Member,amount:discord.app_commands.Range[int,1,1000000]):
  await self.change(ctx.guild.id,member.id,amount); await ctx.send(embed=embed('Étoiles ajoutées',f'+{amount} à {member.mention}.'))
async def setup(bot): await bot.add_cog(Economy(bot))
