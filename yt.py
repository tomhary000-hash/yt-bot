import os
import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, CallbackQueryHandler, CommandHandler, filters, ContextTypes
import yt_dlp

TOKEN = "8635072467:AAFPx63SXdwNOYjp5MGiEkoYWai38L6ZhhE"

user_data = {}

# ===================== UI MENU =====================

MAIN_MENU = [
    [InlineKeyboardButton("🎵 Download MP3", callback_data="menu_mp3")],
    [InlineKeyboardButton("🎬 Download 480p MP4", callback_data="menu_mp4")],
    [InlineKeyboardButton("ℹ️ Help", callback_data="menu_help")]
]

FORMAT_MENU = [
    [InlineKeyboardButton("⚡ MP3 (Fast Audio)", callback_data="mp3")],
    [InlineKeyboardButton("🎬 480p MP4 (With Sound)", callback_data="mp4")],
    [InlineKeyboardButton("🔙 Back", callback_data="back")]
]

# ===================== YT-DLP OPTS =====================

def mp3_opts():
    return {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'concurrent_fragment_downloads': 5,
        'outtmpl': 'audio.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '128',
        }],
    }

def mp4_opts():
    return {
        'format': 'best[height<=480]',
        'merge_output_format': 'mp4',
        'noplaylist': True,
        'concurrent_fragment_downloads': 5,
        'outtmpl': 'video.mp4',
    }

# ===================== START COMMAND =====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 Welcome to Pro YouTube Bot\nSend me a YouTube link 👇",
        reply_markup=InlineKeyboardMarkup(MAIN_MENU)
    )

# ===================== MESSAGE HANDLER =====================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if "youtube.com" in text or "youtu.be" in text:
        user_data[update.effective_chat.id] = text

        await update.message.reply_text(
            "🎯 Choose format:",
            reply_markup=InlineKeyboardMarkup(FORMAT_MENU)
        )
    else:
        await update.message.reply_text("❌ Please send a valid YouTube link")

# ===================== DOWNLOAD ENGINE =====================

def download(url, mode):
    if mode == "mp3":
        opts = mp3_opts()
        file = "audio.mp3"
    else:
        opts = mp4_opts()
        file = "video.mp4"

    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    return file

# ===================== BUTTON HANDLER =====================

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id
    url = user_data.get(chat_id)

    # MENU HANDLING
    if query.data == "menu_help":
        await query.message.reply_text(
            "ℹ️ Just send YouTube link and choose MP3 or 480p MP4"
        )
        return

    if query.data == "back":
        await query.message.reply_text(
            "🏠 Main Menu",
            reply_markup=InlineKeyboardMarkup(MAIN_MENU)
        )
        return

    if query.data in ["menu_mp3", "menu_mp4"]:
        await query.message.reply_text(
            "📩 Now send YouTube link"
        )
        return

    # DOWNLOAD PART
    if not url:
        await query.message.reply_text("❌ No link found")
        return

    await query.message.reply_text("⏳ Downloading... Please wait")

    if query.data == "mp3":
        file = download(url, "mp3")
        await query.message.reply_audio(audio=open(file, "rb"))
        os.remove(file)

    elif query.data == "mp4":
        file = download(url, "mp4")
        await query.message.reply_video(video=open(file, "rb"))
        os.remove(file)

# ===================== MAIN =====================

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button))

    print("🔥 Pro UI Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
