import discord
from discord.ext import commands
import logging

logging.basicConfig(level=logging.INFO)

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ---------------- إعدادات ----------------

WELCOME_CHANNEL_NAME = "الترحيب"

WELCOME_IMAGE_URL = "https://i.postimg.cc/4d6Yww05/lwjw.png"

# -----------------------------------------

@bot.event
async def on_ready():
    print(f"✅ البوت شغال باسم {bot.user}")

@bot.event
async def on_member_join(member):

    channel = discord.utils.get(member.guild.text_channels, name=WELCOME_CHANNEL_NAME)

    if channel is None:
        print("❌ قناة الترحيب غير موجودة")
        return

    server_name = member.guild.name
    member_count = member.guild.member_count

    rules_channel = discord.utils.get(member.guild.text_channels, name="قوانين")
    middlemen_channel = discord.utils.get(member.guild.text_channels, name="روم-الوسطاء")

    rules = rules_channel.mention if rules_channel else "#قوانين"
    middlemen = middlemen_channel.mention if middlemen_channel else "#روم-الوسطاء"

    embed = discord.Embed(
        title=f"🎉 مرحباً بك في {server_name}",
        description=(
            f"👋 أهلاً بك {member.mention}\n"
            f"🔢 أنت العضو رقم **{member_count}**\n\n"
            f"📜 اقرأ {rules}\n"
            f"🌍 Welcome to **{server_name}**!"
        ),
        color=discord.Color.dark_red()
    )

    # صورة الترحيب الكبيرة
    embed.set_image(url=WELCOME_IMAGE_URL)

    # صورة العضو
    avatar = member.avatar.url if member.avatar else member.default_avatar.url
    embed.set_thumbnail(url=avatar)

    embed.set_footer(text=f"{member.name} joined the server")

    await channel.send(embed=embed)


# ضع التوكن هنا
bot.run(os.getenv("MTQ4MDczNzM1OTE2NjMwODM5Mg.GVDHpQ.yLl_ZDNSUf63Tih6VXWwa9pYFb6zLcPEJFHtD8"))