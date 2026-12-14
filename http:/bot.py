import random
from telegram import Update, ChatPermissions
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8788759865:AAFr3Xxe5vibZXJEVKh1XMVKJKdPSWXUfes"

warnings = {}
BAD_WORDS = ["سب", "كلب", "غبي"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("هلا فيك في لولو 🎀\n\n/همس\n/رفع\n/تنزيل\n/كتم\n/فك\n/حظر\n/لعبة\n/صراحة")

async def hamsa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("رد على رسالة الشخص واكتب /همس رسالتك")
        return
    target = update.message.reply_to_message.from_user
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("اكتب الهمسة بعد الأمر")
        return
    try:
        await context.bot.send_message(target.id, f"📩 عندك همسة من القروب:\n\n{text}")
        await update.message.reply_text("تم إرسال الهمسة ✅")
        await update.message.delete()
    except:
        await update.message.reply_text("ما قدرت ارسل له، لازم يكون قد كلم البوت في الخاص")

async def rad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("تمت قراءة الهمسة ✅")

async def check_protect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    text = update.message.text or ""
    user_id = update.message.from_user.id
    for bad in BAD_WORDS:
        if bad in text:
            try: await update.message.delete()
            except: pass
            warnings[user_id] = warnings.get(user_id, 0) + 1
            if warnings[user_id] >= 3:
                await context.bot.restrict_chat_member(update.effective_chat.id, user_id, ChatPermissions(can_send_messages=False))
                await update.message.reply_text("تم كتمه 🔇")
                warnings[user_id] = 0
            else:
                await update.message.reply_text(f"تحذير {warnings[user_id]}/3 ممنوع السب 🚫")
            return

async def promote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return
    uid = update.message.reply_to_message.from_user.id
    await context.bot.promote_chat_member(update.effective_chat.id, uid, can_manage_chat=True, can_delete_messages=True, can_restrict_members=True)
    await update.message.reply_text("تم رفعه مشرف ✅")

async def demote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return
    uid = update.message.reply_to_message.from_user.id
    await context.bot.promote_chat_member(update.effective_chat.id, uid, can_manage_chat=False, can_delete_messages=False, can_restrict_members=False)
    await update.message.reply_text("تم تنزيله ✅")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return
    uid = update.message.reply_to_message.from_user.id
    await context.bot.restrict_chat_member(update.effective_chat.id, uid, ChatPermissions(can_send_messages=False))
    await update.message.reply_text("تم كتمه 🔇")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return
    uid = update.message.reply_to_message.from_user.id
    await context.bot.restrict_chat_member(update.effective_chat.id, uid, ChatPermissions(can_send_messages=True, can_send_media_messages=True))
    await update.message.reply_text("تم فك الكتم ✅")

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return
    uid = update.message.reply_to_message.from_user.id
    await context.bot.ban_chat_member(update.effective_chat.id, uid)
    await update.message.reply_text("تم حظره 🚫")

async def game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = ["ما هي عاصمة اليمن؟", "كم عدد سور القرآن؟", "من هو أول الخلفاء؟"]
    await update.message.reply_text(f"سؤال لولو 🎮:\n{random.choice(q)}")

async def saraha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = ["لو خيروك بين الفلوس والحب ايش تختار؟", "اكثر شي تندمت عليه؟", "من تحب في القروب؟"]
    await update.message.reply_text(f"صراحة 👀:\n{random.choice(q)}")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("همس", hamsa))
app.add_handler(CommandHandler("رد", rad))
app.add_handler(CommandHandler("رفع", promote))
app.add_handler(CommandHandler("تنزيل", demote))
app.add_handler(CommandHandler("كتم", mute))
app.add_handler(CommandHandler("فك", unmute))
app.add_handler(CommandHandler("حظر", ban))
app.add_handler(CommandHandler("لعبة", game))
app.add_handler(CommandHandler("صراحة", saraha))
app.add_handler(MessageHandler(filters.TEXT & filters.GroupType.GROUP, check_protect))
app.run_polling()
