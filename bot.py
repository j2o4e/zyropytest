import os, platform, psutil, asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = '8241804896:AAFP35NCr3bCdikywUdmSrhYensfIAZgBHA'
ALLOWED_USERS = {5233445693, 987654321}   # ضع ID/IDs المسموح لهم فقط

# ──── أوامر الكيبورد ────
def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📤 تحميل ملف", callback_data='dl_file')],
        [InlineKeyboardButton("💻 معلومات الجهاز", callback_data='sys_info')],
        [InlineKeyboardButton("❌ إلغاء", callback_data='cancel')]
    ])

# /start
async def start(update: Update, _: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("اختر أحد الخيارات:", reply_markup=main_menu())

# معالج الضغط على الأزرار
async def button_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if user_id not in ALLOWED_USERS:
        await query.edit_message_text("🚫 غير مسموح لك باستخدام هذا البوت.")
        return

    data = query.data

    if data == 'cancel':
        await query.edit_message_text("👋 تم الإلغاء.")
        return

    if data == 'sys_info':
        uname = platform.uname()
        mem = psutil.virtual_memory()
        info = (
            f"• الاسم: {uname.node}\n"
            f"• النظام: {uname.system} {uname.release}\n"
            f"• المعالج: {uname.processor}\n"
            f"• الذاكرة الكلية: {mem.total // (1024**3)} GB\n"
            f"• المتاح: {mem.available // (1024**3)} GB"
        )
        await query.edit_message_text(info, reply_markup=main_menu())
        return

    if data == 'dl_file':
        await query.edit_message_text("📁 أرسل الآن المسار الكامل للملف (مثلاً):\n"
                                      "C:\\Users\\Admin\\Desktop\\file.pdf")
        ctx.user_data['waiting_path'] = True   # علم ننتظر المسار

# استقبال رسائل النص (المسار)
async def receive_path(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id not in ALLOWED_USERS:
        return

    if ctx.user_data.get('waiting_path'):
        path = update.message.text.strip()
        if not os.path.isfile(path):
            await update.message.reply_text("❌ الملف غير موجود، أرسل مساراً صحيحاً:")
            return
        # إرسال الملف
        try:
            with open(path, 'rb') as f:
                await ctx.bot.send_document(chat_id=user_id, document=f,
                                            caption=f"✅ تم التحميل:\n`{os.path.basename(path)}`",
                                            parse_mode='Markdown')
        except Exception as e:
            await update.message.reply_text(f"⚠️ خطأ أثناء الإرسال:\n{str(e)}")
        finally:
            ctx.user_data['waiting_path'] = False
        return

# تشغيل البوت
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_path))
    print('🤖 البوت شغال...')
    app.run_polling()

if __name__ == '__main__':
    main()
