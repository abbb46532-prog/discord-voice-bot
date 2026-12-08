import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import discord
from discord import app_commands
from discord.ext import commands

# 維持 Render 免費主機運作的連線端口（不會影響 Discord 語音功能）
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

# Discord 語音永久停留機器人
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"{bot.user} 已成功上線！")

@bot.tree.command(name="join", description="讓機器人加入語音頻道並永久停留")
async def join(interaction: discord.Interaction):
    if not interaction.user.voice:
        await interaction.response.send_message("你必須先進入一個語音頻道喔！", ephemeral=True)
        return
    channel = interaction.user.voice.channel
    if interaction.guild.voice_client:
        await interaction.guild.voice_client.move_to(channel)
    else:
        await channel.connect(self_deaf=True, reconnect=True)
    await interaction.response.send_message(f"已進入 **{channel.name}** 並永久停留！")

@bot.tree.command(name="leave", description="中斷機器人的語音連線")
async def leave(interaction: discord.Interaction):
    if interaction.guild.voice_client:
        await interaction.guild.voice_client.disconnect(force=True)
        await interaction.response.send_message("已中斷語音連線。")
    else:
        await interaction.response.send_message("我目前不在語音頻道裡喔！", ephemeral=True)

bot.run(os.environ.get("DISCORD_TOKEN"))



