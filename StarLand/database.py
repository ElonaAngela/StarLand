import asyncpg
from pathlib import Path

class Database:
    def __init__(self, dsn: str): self.dsn, self.pool = dsn, None
    async def connect(self):
        self.pool = await asyncpg.create_pool(self.dsn, min_size=1, max_size=8, command_timeout=30)
        schema = Path(__file__).parent / 'database' / 'schema.sql'
        async with self.pool.acquire() as con: await con.execute(schema.read_text(encoding='utf-8'))
    async def close(self):
        if self.pool: await self.pool.close()
    async def get_setting(self, guild_id, key, default=None):
        async with self.pool.acquire() as c:
            row=await c.fetchrow('SELECT setting_value FROM guild_settings WHERE guild_id=$1 AND setting_key=$2',guild_id,key)
            return row['setting_value'] if row else default
    async def set_setting(self, guild_id, key, value):
        async with self.pool.acquire() as c:
            await c.execute('INSERT INTO guild_settings(guild_id,setting_key,setting_value) VALUES($1,$2,$3) ON CONFLICT(guild_id,setting_key) DO UPDATE SET setting_value=EXCLUDED.setting_value',guild_id,key,str(value))
