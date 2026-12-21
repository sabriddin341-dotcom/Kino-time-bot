import os
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

app = Flask(__name__)

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Salom! Kino Time botiga xush kelibsiz!\n\n"
        "🍿 Tez orada yangi kinolar sizni kutmoqda!"
    )

async def main():
    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    await bot.initialize()
    await bot.start()
    await bot.updater.start_polling()

@app.route("/")
def home():
    return "KINO TIME BOT IS RUNNING!"

if __name__ == "__main__":
    import asyncio
    import threading

    threading.Thread(
        target=lambda: asyncio.run(main()),
        daemon=True
    ).start()

    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 10000)))
