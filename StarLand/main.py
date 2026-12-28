import os, logging, discord
from discord.ext import commands
from dotenv import load_dotenv
import config
from database import Database

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(name)s | %(message)s')

class StarLand(commands.Bot):
    async def setup_hook(self):
        self.db=Database(os.environ['DATABASE_URL'])
        await self.db.connect()
        for name in ('general','setup','tempvoice','moderation','levels','economy','tickets','suggestions','twitch','automod','expressions','owner'):
            await self.load_extension(f'cogs.{name}')
        guild=discord.Object(id=config.GUILD_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
    async def close(self):
        if hasattr(self,'db'): await self.db.close()
        await super().close()

intents=discord.Intents.default()
intents.members=True
intents.message_content=True
intents.voice_states=True
intents.moderation=True
bot=StarLand(command_prefix=config.PREFIX, intents=intents, help_command=None, case_insensitive=True)

@bot.event
async def on_ready():
    logging.info('Connecté comme %s (%s)',bot.user,bot.user.id)

@bot.event
async def on_command_error(ctx,error):
    if isinstance(error,commands.CommandNotFound): return
    if isinstance(error,commands.CheckFailure): msg="Tu n'as pas la permission nécessaire pour cette commande."
    elif isinstance(error,commands.MissingRequiredArgument): msg=f"Il manque un argument : `{error.param.name}`."
    elif isinstance(error,commands.BadArgument): msg="Un des paramètres n'est pas valide."
    elif isinstance(error,commands.CommandOnCooldown): msg=f"Attends encore {error.retry_after:.1f} seconde(s)."
    else:
        logging.exception('Erreur commande',exc_info=error); msg="Une erreur est survenue. Consulte les logs du bot."
    try: await ctx.send(embed=__import__('utils').embed('Oups',msg),delete_after=12)
    except discord.HTTPException: pass

@bot.tree.error
async def on_app_command_error(interaction,error):
    msg="Tu n'as pas la permission nécessaire." if isinstance(error,commands.CheckFailure) else "Une erreur est survenue pendant cette commande."
    if not interaction.response.is_done(): await interaction.response.send_message(embed=__import__('utils').embed('Oups',msg),ephemeral=True)

if __name__=='__main__':
    token=os.getenv('DISCORD_TOKEN')
    if not token: raise SystemExit('DISCORD_TOKEN manquant dans le fichier .env')
    bot.run(token, log_handler=None)
