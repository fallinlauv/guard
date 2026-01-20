import os
import json
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

# =====================
# LOAD ENV
# =====================
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
DISCUSSION_GROUP_ID = os.getenv("DISCUSSION_GROUP_ID")

# =====================
# LOAD CONFIG
# =====================
with open("config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

MESSAGE_TEXT = CONFIG["message_text"]
BUTTONS = CONFIG["buttons"]

# =====================
# LOGGING
# =====================
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# =====================
# /START HANDLER (DM ONLY)
# =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return

    # Kirim foto + caption sekaligus (HTML blockquote)
    await context.bot.send_photo(
        chat_id=update.effective_chat.id,
        photo="https://i.postimg.cc/3wdBs6LJ/Asset-2xxxhdpi.png",
        caption=(
            "<blockquote>"
            "<b>Pusat Pengaduan &amp; Layanan Transaksi Resmi</b>\n\n"
            "Kami berkomitmen menciptakan lingkungan transaksi yang "
            "transparan dan bebas dari penipuan."
            "</blockquote>"
        ),
        parse_mode="HTML"
    )


# =====================
# AUTO COMMENT HANDLER (DIPERTAHANKAN)
# =====================
async def auto_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_chat.id) != DISCUSSION_GROUP_ID:
        return

    if not update.message.is_automatic_forward and not update.message.forward_from_chat:
        return

    keyboard = [
        [InlineKeyboardButton(btn["text"], url=btn["url"])]
        for btn in BUTTONS
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=MESSAGE_TEXT,
            reply_to_message_id=update.message.message_id,
            reply_markup=reply_markup
        )
    except Exception as e:
        logging.error(f"Gagal mengirim komentar: {e}")

# =====================
# MAIN
# =====================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, auto_comment))

    print("Bot berjalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
