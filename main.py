
import os
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from google import genai

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك! أنا ZAID، مساعدك الذكي. كيف أستطيع مساعدتك؟"
    )

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text

    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-2.5-flash",
            contents=question
        )
        await update.message.reply_text(response.text or "لم أتمكن من الإجابة.")
    except Exception:
        await update.message.reply_text(
            "حدث خطأ مؤقت. حاول مرة أخرى."
        )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, chat)
    )

    print("ZAID Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
