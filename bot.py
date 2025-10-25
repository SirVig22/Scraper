import discord
from discord.ext import tasks, commands
import time
from fastapi import FastAPI, Request
import uvicorn
import asyncio
from discord.ext import tasks

BOT = commands.Bot(command_prefix="!", intents=discord.Intents.all())
client = discord.Client(intents=discord.Intents.all())

start_time = time.time()

app = FastAPI()

@app.post("/new_ad")
async def new_ad(request: Request):
    data = await request.json()
    channel = BOT.get_channel(1409826525821407313)
    if channel:
        message = (
            f"@everyone \n"
            f"**New ad found!**\n"
            f"**Title:** {data['title']}\n"
            f"**Price:** {data['price']}\n"
            f"**Link:** {data['url']}"
        )
        await channel.send(message)
    return {"status": "sent"}     

#EVENTS
@BOT.event
async def on_ready():
    print(f"Logged in as {BOT.user}")
    channel_id = 1409826525821407313
    channel = BOT.get_channel(channel_id)
    if channel:
        await channel.send("Online!")
    else:
        print("Channel was not found")

#COMMANDS
@BOT.command()
async def uptime(ctx):
    uptime = int(time.time() - start_time)
    hours, remainder = divmod(uptime, 3600)
    minutes, seconds = divmod(remainder, 60)
    await ctx.send(f"Uptime: {hours}h {minutes}m {seconds}s")

@BOT.command()
async def ping(ctx):
    await ctx.send("@everyone :money_mouth:")

async def start_servers():
    config = uvicorn.Config(app, host="0.0.0.0", port=8000, loop="asyncio")
    server = uvicorn.Server(config)
    asyncio.create_task(server.serve())  
    #await BOT.start("")

asyncio.run(start_servers())