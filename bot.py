
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler
from fetcher import fetch_data, find_crypto
from analyzer import analyze_crypto
from chart import generate_chart
import asyncio
import os

TELEGRAM_TOKEN = "8575704419:AAFteJuuz4CafeVvexzqYvxGeuauh7Xb8IU"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Benvenuto! Usa /crypto btc oppure /crypto sol")

async def crypto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args)==0:
        return await update.message.reply_text("Usa: /crypto bitcoin")

    symbol=context.args[0].lower()
    data=fetch_data(symbol)

    # 🔥 Se ci sono più risultati → mostra pulsanti
    if isinstance(data, list):
        keyboard=[]
        for coin in data[:20]:
            keyboard.append([InlineKeyboardButton(coin["name"], callback_data=f"choose_{coin['id']}")])

        markup=InlineKeyboardMarkup(keyboard)
        return await update.message.reply_text(
            f"🔎 Risultati trovati per '{symbol}':",
            reply_markup=markup
        )

    if data is None or "prices_df" not in data:
        return await update.message.reply_text("❌ Crypto non trovata.")

    analysis=analyze_crypto(data)
    chart_path=generate_chart(data, symbol)

    if update.message:
        await update.message.reply_photo(
            open(chart_path,"rb"),
            caption=analysis,
            parse_mode="Markdown"
        )

async def button_choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query=update.callback_query
    await query.answer()

    coin_id=query.data.replace("choose_","")
    data=fetch_data(coin_id)

    if data is None or "prices_df" not in data:
        return await query.edit_message_text("❌ Errore nel recupero dei dati.")

    analysis=analyze_crypto(data)
    chart_path=generate_chart(data, coin_id)

    await query.edit_message_media(InputMediaPhoto(open(chart_path, "rb")))
    await query.edit_message_caption(caption=analysis, parse_mode="Markdown")

def main():
    app=ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("crypto", crypto))
    app.add_handler(CallbackQueryHandler(button_choose, pattern="choose_"))
    print("BOT AVVIATO")
    WEBHOOK_URL = f"https://{os.environ.get('RENDER_EXTERNAL_HOSTNAME')}/{TELEGRAM_TOKEN}"

    app.run_webhook(
        listen="0.0.0.0",
        port=10000,
        url_path=TELEGRAM_TOKEN,
        webhook_url=WEBHOOK_URL
    )

if __name__=="__main__":
    main()
