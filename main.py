import os
from dotenv import load_dotenv

from telegram.ext import Application, CommandHandler, CallbackQueryHandler

from db.session import engine, Base
from db import models  # IMPORTANT: register models

from bot.handlers import (
    start,
    book_slot,
    handle_slot_selection,
    my_bookings,
    admin_panel,
    create_slot,
    admin_list_slots,
    cancel_slot,
    cancel_booking,
    export_csv
)


# 🔐 Load environment variables FIRST
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in .env file")


# 🗄️ Create tables
def create_tables():
    Base.metadata.create_all(bind=engine)


# 🚀 Main function
def main():
    # ✅ Create DB tables before starting bot
    create_tables()

    # 🤖 Initialize bot
    app = Application.builder().token(BOT_TOKEN).build()

    # =========================
    # ✅ COMMAND HANDLERS
    # =========================
    app.add_handler(CommandHandler("start", start))

    # =========================
    # 👤 USER ACTIONS
    # =========================
    app.add_handler(CallbackQueryHandler(book_slot, pattern="^book_slot$"))
    app.add_handler(CallbackQueryHandler(my_bookings, pattern="^my_bookings$"))
    app.add_handler(CallbackQueryHandler(handle_slot_selection, pattern="^slot_"))

    # =========================
    # ⚙️ ADMIN ACTIONS
    # =========================
    app.add_handler(CallbackQueryHandler(admin_panel, pattern="^admin_panel$"))
    app.add_handler(CallbackQueryHandler(create_slot, pattern="^create_slot$"))
    app.add_handler(CallbackQueryHandler(admin_list_slots, pattern="^admin_list_slots$"))
    app.add_handler(CallbackQueryHandler(cancel_slot, pattern="^cancel_slot_"))
    app.add_handler(CallbackQueryHandler(export_csv, pattern="^export_csv$"))
    app.add_handler(CallbackQueryHandler(cancel_booking, pattern="^cancel_booking_"))
    print("Bot is running...")
    app.run_polling()


# ▶️ Entry point
if __name__ == "__main__":
    main()