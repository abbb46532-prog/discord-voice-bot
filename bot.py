import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import discord
from discord import app_commands
from discord.ext import commands

# 維持 Render 免費主機運作的連線端口
class KeepAliveHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_web():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), KeepAliveHandler)
    server.serve_forever()

threading.Thread(target=run_web, daemon=True).start()

# 啟用必要的 Intents 權限以讀取成員與語音狀態
intents = discord.Intents.default()
intents.members = True
intents.voice_states = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"{bot.user} 已成功上線！")

@bot.tree.command(name="join", description="讓機器人加入你的語音頻道並永久停留")
async def join(interaction: discord.Interaction):
    if not interaction.user.voice:
        await interaction.response.send_message("你必須先進入一個語音頻道喔！", ephemeral=True)
        return
    
    channel = interaction.user.voice.channel
    if interaction.guild.voice_client:
        await interaction.guild.voice_client.move_to(channel)
    else:
        await channel.connect(self_deaf=True, reconnect=True)
        
    await interaction.response.send_message(f"已進入 **{channel.name}** 並永久停留！", ephemeral=True)

@bot.tree.command(name="leave", description="中斷機器人的語音連線")
async def leave(interaction: discord.Interaction):
    if interaction.guild.voice_client:
        await interaction.guild.voice_client.disconnect()
        await interaction.response.send_message("已退出語音頻道！", ephemeral=True)
    else:
        await interaction.response.send_message("機器人目前不在任何語音頻道中！", ephemeral=True)

bot.run(os.environ.get("DISCORD_TOKEN"))
