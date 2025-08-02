import logging
import json
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Логирование
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Путь к JSON-файлу
BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "wallets.json"

# Загрузка/сохранение
def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r") as f:
            raw = json.load(f)
            return defaultdict(list, {
                int(k): [(addr, datetime.fromisoformat(dt)) for addr, dt in v] for k, v in raw.items()
            })
    return defaultdict(list)

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump({str(k): [(addr, dt.isoformat()) for addr, dt in v] for k, v in user_wallets.items()}, f)

# Данные
user_wallets = load_data()

# Команды
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я бот для хранения адресов контрактов. Используй /add, /delete, /show, /today, /week")

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if context.args:
        address = context.args[0]
        existing = [addr for addr, _ in user_wallets[user_id]]
        if address in existing:
            await update.message.reply_text(f"Адрес {address} уже добавлен.")
        else:
            user_wallets[user_id].append((address, datetime.now()))
            save_data()
            await update.message.reply_text(f"Адрес {address} добавлен.")
    else:
        await update.message.reply_text("Пожалуйста, укажи адрес: /add <адрес>")

async def delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if context.args:
        address = context.args[0]
        original = len(user_wallets[user_id])
        user_wallets[user_id] = [(a, dt) for a, dt in user_wallets[user_id] if a != address]
        if len(user_wallets[user_id]) < original:
            save_data()
            await update.message.reply_text(f"Адрес {address} удалён.")
        else:
            await update.message.reply_text(f"Адрес {address} не найден.")
    else:
        await update.message.reply_text("Пожалуйста, укажи адрес: /delete <адрес>")

async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    addresses = user_wallets[user_id]
    if not addresses:
        await update.message.reply_text("Список адресов пуст.")
    else:
        msg = "Список адресов:\n" + "\n".join([addr for addr, _ in addresses])
        await update.message.reply_text(msg)

async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    today = datetime.now().date()
    todays = [addr for addr, dt in user_wallets[user_id] if dt.date() == today]
    if not todays:
        await update.message.reply_text("Сегодня не было добавлено ни одного адреса.")
    else:
        await update.message.reply_text("Адреса, добавленные сегодня:\n" + "\n".join(todays))

async def week(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    since = datetime.now() - timedelta(days=7)
    recent = [addr for addr, dt in user_wallets[user_id] if dt >= since]
    if not recent:
        await update.message.reply_text("За последнюю неделю не было добавлено ни одного адреса.")
    else:
        await update.message.reply_text("Адреса за неделю:\n" + "\n".join(recent))

# Запуск
def main():
    app = ApplicationBuilder().token("8322291623:AAEjrk3PnKs-0dnd2ij6t65zwiljNUyy_eY").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("delete", delete))
    app.add_handler(CommandHandler("show", show))
    app.add_handler(CommandHandler("today", today))
    app.add_handler(CommandHandler("week", week))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
