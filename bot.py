from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from mega import Mega
import os
import asyncio

BOT_TOKEN = os.getenv("8587682532:AAEmsUW-TsDTjgvYsa99lxyZprLqP2chpdY")

mega = Mega()
m = mega.login()  # anonymous login

async def start(update: Update, context):
    await update.message.reply_text("Send me a *public MEGA link* to stream a video.")

async def handle(update: Update, context):
    url = update.message.text.strip()

    if "mega.nz" not in url:
        await update.message.reply_text("❌ Please send a valid MEGA link.")
        return

    await update.message.reply_text("⏳ Downloading from MEGA…")

    # Download into /tmp (Render allows writing here)
    try:
        file_path = m.download_url(url, dest_path="/tmp")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")
        return

    await update.message.reply_text("📤 Uploading to Telegram…")

    try:
        # Send as streamable video if possible
        await update.message.reply_video(
            video=open(file_path, "rb"),
            caption="Here is your streamable video."
        )
    except:
        # For non-video files
        await update.message.reply_document(
            document=open(file_path, "rb"),
            caption="File downloaded."
        )

    # Delete to free space on Render
    os.remove(file_path)

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT, handle))

    print("Bot running on Render…")
    app.run_polling()