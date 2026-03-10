import discord
from discord.ext import commands
import logging
import asyncio
from datetime import timedelta

logging.basicConfig(level=logging.WARNING)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="", intents=intents)

warnings = {}  # تخزين التحذيرات

# الرتب المسموح لها باستخدام أوامر الإدارة (ما عدا الكيك والباند يحتاج باشا البلد فقط)
ALLOWED_ROLES = ["باشا البلد", "𝕺ₙ 𝓣𝓱𝓮 𝓚𝓲𝓷𝓰", "𝕺ₙ مسؤول إداره"]

def has_allowed_role(ctx):
    """تتحقق إذا كان المستخدم عنده واحدة من الرتب المسموح بها"""
    if any(role.name in ALLOWED_ROLES for role in ctx.author.roles):
        return True
    return False

def is_basha(ctx):
    """تتحقق إذا كان المستخدم عنده رتبة باشا البلد فقط"""
    return any(role.name == "باشا البلد" for role in ctx.author.roles)

@bot.event
async def on_ready():
    print(f"البوت شغال كـ {bot.user}")

# ------------------- ردود تلقائية -------------------
@bot.event
async def on_message(message):
    # منع البوت من الرد على نفسه
    if message.author == bot.user:
        return

    # رد على السلام عليكم
    if message.content.strip() == "السلام عليكم":
        await message.channel.send("وعليكم السلام ورحمة الله وبركاته")

    # رد على النقطة "."
    elif message.content.strip() == ".":
        await message.channel.send("شيلها يا حبيبي")

    # معالجة الأوامر الأخرى (مهم عشان الأوامر تشتغل)
    await bot.process_commands(message)

# ------------------- أمر ت (تحذير) -------------------
@bot.command(name="ت")
async def warn(ctx, member: discord.Member):
    if member == bot.user:
        msg = await ctx.send("لا يمكن تحذير البوت!")
        await asyncio.sleep(3)
        await msg.delete()
        return

    warnings[member.id] = warnings.get(member.id, 0) + 1
    count = warnings[member.id]

    try:
        await member.send(f"⚠️ لقد تلقيت تحذيراً في سيرفر **{ctx.guild.name}**!\nعدد تحذيراتك الآن: {count}")
    except:
        pass

    msg = await ctx.send(f"🔴 تم إعطاؤك تحذير {member.mention}\nعدد التحذيرات: {count}")
    await asyncio.sleep(3)
    await msg.delete()

# ------------------- أمر تحذيرات -------------------
@bot.command(name="تحذيرات")
async def show_warnings(ctx, member: discord.Member):
    count = warnings.get(member.id, 0)
    msg = await ctx.send(f"{member.mention} لديه {count} تحذيرات ⚠️")
    await asyncio.sleep(3)
    await msg.delete()

# ------------------- أمر حذف -------------------
@bot.command(name="حذف")
async def clear(ctx, amount: int):
    if not ctx.author.guild_permissions.manage_messages:
        msg = await ctx.send("❌ مش عندك صلاحية لإدارة الرسائل.")
        await asyncio.sleep(3)
        await msg.delete()
        return

    await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f"🧹 تم مسح {amount} رسالة", delete_after=3)

# ------------------- أمر قفل الشات -------------------
@bot.command(name="ق")
async def lock_channel(ctx):
    if not has_allowed_role(ctx):
        await ctx.send("❌ مش عندك إذن تستخدم هذا الأمر.")
        return

    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
    msg = await ctx.send("🔒 تم قفل الشات.")
    await asyncio.sleep(3)
    await msg.delete()

# ------------------- أمر فتح الشات -------------------
@bot.command(name="ف")
async def unlock_channel(ctx):
    if not has_allowed_role(ctx):
        await ctx.send("❌ مش عندك إذن تستخدم هذا الأمر.")
        return

    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
    msg = await ctx.send("🔓 تم فتح الشات.")
    await asyncio.sleep(3)
    await msg.delete()

# ------------------- أمر تايم (ميوت مؤقت) -------------------
@bot.command(name="تايم")
async def timeout(ctx, member: discord.Member, duration: str):
    if not has_allowed_role(ctx):
        await ctx.send("❌ مش عندك إذن تستخدم هذا الأمر.")
        return

    # تحليل المدة: مثال 10د = 10 دقائق، 2س = ساعتين
    try:
        if duration.endswith("د"):
            minutes = int(duration[:-1])
            delta = timedelta(minutes=minutes)
        elif duration.endswith("س"):
            hours = int(duration[:-1])
            delta = timedelta(hours=hours)
        else:
            await ctx.send("❌ صيغة خاطئة. استخدم مثلاً: `10د` للدقائق أو `2س` للساعات")
            return
    except ValueError:
        await ctx.send("❌ صيغة خاطئة. اكتب رقم صحيح متبوع بـ 'د' أو 'س'.")
        return

    # تطبيق الميوت باستخدام timeout الخاص بـ Discord (ميزة حديثة)
    try:
        await member.timeout(delta, reason=f"تم تايم بواسطة {ctx.author}")
        msg = await ctx.send(f"✅ {member.mention} تم تايـمه لمدة {duration}.")
        await asyncio.sleep(3)
        await msg.delete()
    except discord.Forbidden:
        await ctx.send("❌ مش عندي صلاحية أعمل تايم للعضو.")
    except Exception as e:
        await ctx.send(f"❌ حصل خطأ: {e}")

# ------------------- أمر انطر (كيك) -------------------
@bot.command(name="انطر")
async def kick(ctx, member: discord.Member):
    if not is_basha(ctx):
        await ctx.send("❌ فقط باشا البلد يقدر يستخدم هذا الأمر.")
        return

    try:
        await member.kick(reason=f"تم طرده بواسطة {ctx.author}")
        await ctx.send(f"👢 {member.mention} تم طرده من السيرفر.")
    except discord.Forbidden:
        await ctx.send("❌ مش عندي صلاحية أطرد العضو.")
    except Exception as e:
        await ctx.send(f"❌ حصل خطأ: {e}")

# ------------------- أمر انطر ابلكاش (باند) -------------------
@bot.command(name="تفو")
async def ban(ctx, member: discord.Member):
    if not is_basha(ctx):
        await ctx.send("❌ فقط باشا البلد يقدر يستخدم هذا الأمر.")
        return

    try:
        await member.ban(reason=f"تم حظره بواسطة {ctx.author}")
        await ctx.send(f"🔨 {member.mention} تم حظره من السيرفر.")
    except discord.Forbidden:
        await ctx.send("❌ مش عندي صلاحية أحظر العضو.")
    except Exception as e:
        await ctx.send(f"❌ حصل خطأ: {e}")

# شغل البوت (ضع التوكن الجديد)
bot.run(os.getenv("MTQ4MDczNzM1OTE2NjMwODM5Mg.GVDHpQ.yLl_ZDNSUf63Tih6VXWwa9pYFb6zLcPEJFHtD8"))