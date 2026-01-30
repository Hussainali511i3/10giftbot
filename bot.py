import json
import random
import asyncio
from datetime import datetime, timedelta

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ====== الإعدادات ======
BOT_TOKEN = "8155579606:AAFxc9ZJ6j1SAqEb9scTI1P1YrtQk1RAAx0"
ADMINS = [5638954248, 7853380905]
CHANNEL_LINK = "https://t.me/yourchannel"
DATA_FILE = "users.json"
# ======================


def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def random_gift():
    gifts = (
        ["⚡ إضافة نيترو لا نهائي"] * 10 +
        ["🎮 ربحت حساب ثاني"] * 10 +
        ["🚗⚡ نيترو + سرعة سيارة"] * 10 +
        ["🎉 جائزة خاصة"] * 5 +
        ["❌ حظ أوفر"] * 65
    )
    return random.choice(gifts)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = str(user.id)
    username = f"@{user.username}" if user.username else "لا يوجد"
    now = datetime.now()

    data = load_data()

    # أول مرة
    if user_id not in data:
        data[user_id] = {
            "used": False,
            "time": None
        }
        save_data(data)

        await update.message.reply_text(
            f"👋 أهلاً {user.first_name}\n\n"
            f"📢 اشترك في القناة أولاً:\n{CHANNEL_LINK}\n\n"
            f"ثم اضغط /start مرة ثانية لاستلام هديتك 🎁"
        )
        return

    user_data = data[user_id]

    # تحقق 24 ساعة
    if user_data["used"]:
        last_time = datetime.fromisoformat(user_data["time"])
        if now - last_time < timedelta(hours=24):
            remaining = timedelta(hours=24) - (now - last_time)
            h = remaining.seconds // 3600
            m = (remaining.seconds % 3600) // 60
            await update.message.reply_text(
                f"⏳ لقد استلمت هديتك مسبقًا\n"
                f"🔁 حاول بعد {h} ساعة و {m} دقيقة"
            )
            return

    # سحب الهدية
    gift = random_gift()
    user_data["used"] = True
    user_data["time"] = now.isoformat()
    save_data(data)

    await update.message.reply_text(
        f"🎉 مبروك!\n\n"
        f"🎁 هديتك:\n{gift}"
    )

    # إشعار الأدمن مع المعرف
    for admin_id in ADMINS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=(
                    "📥 سحب هدية جديد\n\n"
                    f"👤 الاسم: {user.first_name}\n"
                    f"🔗 المعرف: {username}\n"
                    f"🆔 ID: {user.id}\n"
                    f"🎁 الهدية: {gift}\n"
                    f"🕒 الوقت: {now.strftime('%Y-%m-%d %H:%M:%S')}"
                )
            )
        except:
            pass


def main():
    # Event Loop متوافق مع Python 3.14
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    print("🤖 Bot is running...")
    app.run_polling(close_loop=False)


if __name__ == "__main__":
    main()