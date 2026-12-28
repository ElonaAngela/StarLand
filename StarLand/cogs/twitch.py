import os, aiohttp, discord
from discord.ext import commands, tasks
from utils import embed

class Twitch(commands.Cog):
 def __init__(self,bot):
  self.bot=bot; self.token=None; self.token_expiry=0; self.was_live=False; self.last_stream_id=None
  self.poll.start()
 def cog_unload(self): self.poll.cancel()
 async def get_token(self):
  cid=os.getenv('TWITCH_CLIENT_ID'); secret=os.getenv('TWITCH_CLIENT_SECRET')
  if not cid or not secret: return None
  import time
  if self.token and time.time()<self.token_expiry-60: return self.token
  async with aiohttp.ClientSession() as s:
   async with s.post('https://id.twitch.tv/oauth2/token',params={'client_id':cid,'client_secret':secret,'grant_type':'client_credentials'}) as r:
    if r.status!=200: return None
    data=await r.json(); self.token=data['access_token']; self.token_expiry=time.time()+data['expires_in']; return self.token
 @tasks.loop(seconds=90)
 async def poll(self):
  login=os.getenv('TWITCH_CHANNEL','alegna_spahiu'); cid=os.getenv('TWITCH_CLIENT_ID'); token=await self.get_token()
  if not token or not cid: return
  headers={'Client-ID':cid,'Authorization':f'Bearer {token}'}
  try:
   async with aiohttp.ClientSession() as s:
    async with s.get('https://api.twitch.tv/helix/streams',params={'user_login':login},headers=headers) as r:
     if r.status!=200: return
     data=await r.json(); streams=data.get('data',[])
   live=bool(streams)
   if live:
    stream=streams[0]
    if stream['id']!=self.last_stream_id:
     self.last_stream_id=stream['id']; self.was_live=True
     for guild in self.bot.guilds:
      cid2=await self.bot.db.get_setting(guild.id,'twitch'); ch=guild.get_channel(int(cid2)) if cid2 else None
      if ch:
       e=embed('Alegna est en live !',f'♡ **{stream["title"]}**\nJeu : {stream.get("game_name") or "Catégorie non précisée"}\nhttps://twitch.tv/{login}'); e.set_image(url=stream['thumbnail_url'].replace('{width}','1280').replace('{height}','720')); await ch.send(embed=e)
   else: self.last_stream_id=None; self.was_live=False
  except Exception: return
 @poll.before_loop
 async def before_poll(self): await self.bot.wait_until_ready()
 @commands.hybrid_command(name='live',description='Annoncer un live Twitch')
 async def live(self,ctx,*,message:str='Le live commence !'):
  await ctx.send(embed=embed('En live',f'{message}\nhttps://twitch.tv/{os.getenv("TWITCH_CHANNEL","alegna_spahiu")}'))
async def setup(bot): await bot.add_cog(Twitch(bot))
