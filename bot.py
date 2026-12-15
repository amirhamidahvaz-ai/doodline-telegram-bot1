
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
PORT = int(os.getenv("PORT", "10000"))
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL")

keyboard = [
    ["خطرات ویپ و نیکوتین"],
    ["تفاوت کلی ویپ و پاد"],
    ["پشتیبانی"],
    ["🌐 وب‌سایت"],
    ["🧹 حذف پیام‌های قبلی"]
]


async def send_tracked(update, context, text, **kwargs):
    msg = await update.effective_message.reply_text(text, **kwargs)
    context.user_data.setdefault("bot_message_ids", []).append(
        msg.message_id
    )
    return msg


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    menu = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await send_tracked(
        update,
        context,
        "به DOODLINE SUPPORT خوش آمدید 💜",
        reply_markup=menu
    )


async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message is None or update.message.text is None:
        return

    text = update.message.text

    if text == "🧹 حذف پیام‌های قبلی":
        ids = context.user_data.get("bot_message_ids", [])
        chat_id = update.effective_chat.id
        deleted = 0
        failed = 0

        for mid in ids:
            try:
                await context.bot.delete_message(chat_id, mid)
                deleted += 1
            except Exception as e:
                failed += 1
                print(f"خطای حذف پیام {mid}: {e}")

        context.user_data["bot_message_ids"] = []

        await send_tracked(
            update,
            context,
            f"حذف‌شده: {deleted}\nناموفق: {failed}",
            reply_markup=ReplyKeyboardMarkup(
                keyboard,
                resize_keyboard=True
            )
        )
        return

    if text == "خطرات ویپ و نیکوتین":
        answer = """ویپ و پاد از محصولات سیگار الکترونیکی هستند.
بسیاری از آن‌ها حاوی نیکوتین هستند.
نیکوتین ماده‌ای وابستگی‌آور است.
مصرف نیکوتین می‌تواند بر رشد مغز نوجوانان اثر منفی بگذارد.
مصرف این محصولات ممکن است ضربان قلب را افزایش دهد.
مواد موجود در بخار می‌توانند دستگاه تنفسی را تحریک کنند.
حتی محصولات بدون نیکوتین نیز لزوماً بی‌خطر نیستند.
بهترین راه پیشگیری، دوری از مصرف آن‌هاست."""

    elif text == "تفاوت کلی ویپ و پاد":
        answer = """ویپ و پاد هر دو در گروه سیگارهای الکترونیکی قرار می‌گیرند.
تفاوت آن‌ها بیشتر در طراحی و ساختار است.
ویپ‌ها معمولاً طراحی بزرگ‌تری دارند.
پادها معمولاً کوچک‌تر و جمع‌وجورتر هستند.
ساختار داخلی این دو محصول متفاوت است.
هر دو ممکن است حاوی نیکوتین باشند.
نیکوتین می‌تواند وابستگی ایجاد کند.
هیچ‌کدام را نمی‌توان کاملاً بی‌خطر دانست."""

    elif text == "پشتیبانی":
        answer = "برای ارتباط عمومی: @Doodlinee"

    elif text == "🌐 وب‌سایت":
        answer = "ورود به وب‌سایت:\nhttps://doodlineahvaz.ir/"

    else:
        answer = "لطفاً یکی از دکمه‌های منو را انتخاب کنید."

    await send_tracked(update, context, answer)


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است")

    if not WEBHOOK_SECRET:
        raise RuntimeError("WEBHOOK_SECRET تنظیم نشده است")

    if not RENDER_URL:
        raise RuntimeError("RENDER_EXTERNAL_URL تنظیم نشده است")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, messages)
    )

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=WEBHOOK_SECRET,
        webhook_url=f"{RENDER_URL}/{WEBHOOK_SECRET}",
        secret_token=WEBHOOK_SECRET,
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()
