import os
import asyncio
from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import AsyncOpenAI

# ===== KEEP-ALIVE (buat monitoring via web) =====
app = Flask('')
@app.route('/')
def home():
    return "Bot is alive and kicking!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ===== AMBIL TOKEN DARI ENVIRONMENT =====
TOKEN = os.getenv('8505394897:AAFJ4ZmgPrjeteMQmClggDc0hiMI89ayZtc')
DEEPSEEK_API_KEY = os.getenv('sk-95048de9d7044b03bffe10d63cc6f143')

if not TOKEN or not DEEPSEEK_API_KEY:
    raise Exception("ERROR: Token atau API Key belum di-set di Environment Variables!")

# ===== INIT AI CLIENT =====
client = AsyncOpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com/v1")

# ===== PROMPT SISTEM (kalo mau kasih karakter) =====
SYSTEM_PROMPT = (
    "Kamu adalah asisten AI yang cerdas dan ramah. "
    "Gaya bicaramu santai, pake bahasa Indonesia, dan suka bantu orang."
)

# ===== FUNGSI BOT =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Halo! Saya bot AI siap membantu. Kirim pesan apa saja.")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_msg = update.message.text
    try:
        resp = await client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg}
            ],
            temperature=0.7
        )
        answer = resp.choices[0].message.content
        await update.message.reply_text(answer)
    except Exception as e:
        await update.message.reply_text(f"Maaf, terjadi error: {str(e)}")

# ===== MAIN =====
def main():
    # Jalankan web server kecil untuk keep-alive (biar bisa dipantau)
    keep_alive()

    # Inisialisasi bot Telegram
    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("Bot mulai berjalan...")
    bot.run_polling()

if __name__ == '__main__':
    main()