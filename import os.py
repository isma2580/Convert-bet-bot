import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# Stocke temporairement les codes utilisateurs
user_data = {}

# Fonction fictive de conversion entre plateformes
def convert_code(code: str, from_platform: str, to_platform: str):
    # Ajoutez ici une vraie logique si nécessaire
    return f"{to_platform[:3].upper()}-{code[::-1]}"

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Envoyez-moi un *code de pari* (ex: SportyBet) pour commencer.", parse_mode="Markdown")

# Lorsque l'utilisateur envoie un code
async def handle_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    code = update.message.text.strip()

    if not code.isalnum():
        await update.message.reply_text("❌ Code invalide. Veuillez réessayer.")
        return

    # Sauvegarde du code pour l'utilisateur
    user_data[user_id] = {"code": code}

    # Affiche les plateformes source disponibles
    platforms = ["SportyBet", "1xBet", "BetPawa", "Bet9ja"]
    keyboard = [[InlineKeyboardButton(name, callback_data=f"from_{name}")] for name in platforms]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("🧭 Choisissez la plateforme source :", reply_markup=reply_markup)

# Gestion des boutons
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    if user_id not in user_data:
        await query.edit_message_text("❌ Session expirée. Veuillez renvoyer le code.")
        return

    if data.startswith("from_"):
        from_platform = data.split("_")[1]
        user_data[user_id]["from"] = from_platform

        # Affiche les plateformes cibles (autres que la source)
        options = [p for p in ["SportyBet", "1xBet", "BetPawa", "Bet9ja"] if p != from_platform]
        keyboard = [[InlineKeyboardButton(p, callback_data=f"to_{p}")] for p in options]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(f"✅ Source : *{from_platform}*\n📌 Choisissez la plateforme cible :", parse_mode="Markdown", reply_markup=reply_markup)

    elif data.startswith("to_"):
        to_platform = data.split("_")[1]
        code = user_data[user_id]["code"]
        from_platform = user_data[user_id]["from"]

        result = convert_code(code, from_platform, to_platform)
        await query.edit_message_text(
            f"🎫 Code d’origine ({from_platform}): {code}\n🔁 Conversion vers {to_platform}: {result}",
            parse_mode="Markdown"
        )
        # Nettoyage (optionnel)
        user_data.pop(user_id, None)

# Lancement
if name == "main":
    TOKEN = os.getenv("7712287660:AAHkGLbAevBjJNIYYvT_AugOnOCj1nU2RKY")
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_code))
    app.add_handler(CallbackQueryHandler(handle_buttons))

    print("🤖 Bot multi-plateformes en ligne...")
    app.run_polling()

