import logging
import os
import json
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from telegram import Update, BotCommand
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Налаштування логування
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Підключення до Google Sheets
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds_dict = json.loads(os.getenv("GOOGLE_CREDENTIALS"))
creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
client = gspread.authorize(creds)

# Отримання робочого листа
spreadsheet_url = os.getenv("SHEET_URL")
spreadsheet = client.open_by_url(spreadsheet_url)
worksheet = spreadsheet.sheet1

# Обробник команди /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привіт! Я бот танцювальної студії")

# Обробник команди /check
async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    values = worksheet.get_all_values()

    header = values[0]
    id_index = header.index("Telegram ID") if "Telegram ID" in header else None

    if id_index is None:
        await update.message.reply_text("У таблиці не знайдено колонку 'Telegram ID'.")
        return

    for row in values[1:]:
        if len(row) > id_index and row[id_index] == user_id:
            name = row[0]
            visit_count = row[2] if len(row) > 2 else "н/д"
            days_left = row[3] if len(row) > 3 else "н/д"
            await update.message.reply_text(
                f"Ім'я: {name}\nВідвідувань: {visit_count}\nДнів до завершення: {days_left}"
            )
            return

    await update.message.reply_text("Ваш ID не знайдено в таблиці.")

# Точка входу
if __name__ == "__main__":
    token = os.getenv("BOT_TOKEN")
    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check", check))

    # Встановлюємо команди бота, щоб вони відображались у Telegram
    app.bot.set_my_commands([
        BotCommand("check", "Перевірити своє відвідування")
    ])

    print("Бот запущено...")
    app.run_polling()

