from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from db.session import SessionLocal
from bot.keyboards import main_menu, slots_keyboard
from bot.services.slot_service import SlotService
from bot.services.booking_service import BookingService
from db.models import Booking

from datetime import date, time
import os
import csv


# 🔐 Admin check (FIXED)
def is_admin(user_id: int):
    admin_ids = os.getenv("ADMIN_TELEGRAM_IDS", "")
    if not admin_ids:
        return False
    return user_id in list(map(int, admin_ids.split(",")))


# ✅ /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user

    await update.message.reply_text(
        "👋 Welcome!",
        reply_markup=main_menu(is_admin(user.id))
    )


# 📅 Show slots
async def book_slot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    db = SessionLocal()
    try:
        slots = SlotService.list_slots(db)

        if not slots:
            await query.edit_message_text("No slots available")
            return

        await query.edit_message_text(
            "Select a slot:",
            reply_markup=slots_keyboard(slots)
        )
    finally:
        db.close()


# ✅ Book slot
async def handle_slot_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    slot_id = int(query.data.split("_")[1])
    db = SessionLocal()
    user = query.from_user

    try:
        BookingService.book_slot(db, slot_id, user.id, user.first_name)
        await query.edit_message_text("✅ Booking confirmed!")
    except Exception as e:
        await query.edit_message_text(f"❌ {str(e)}")
    finally:
        db.close()

async def my_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    db = SessionLocal()
    user = query.from_user

    try:
        bookings = BookingService.get_user_bookings(db, user.id)

        if not bookings:
            await query.edit_message_text("No bookings found")
            return

        keyboard = []

        for b in bookings:
            text = f"Slot {b.slot_id} - {b.status}"

            keyboard.append([
                InlineKeyboardButton(text, callback_data="ignore"),
                InlineKeyboardButton("❌ Cancel", callback_data=f"cancel_booking_{b.id}")
            ])

        await query.edit_message_text(
            "📖 Your bookings:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    finally:
        db.close()

# ⚙️ Admin panel
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_text("❌ Unauthorized")
        return

    keyboard = [
        [InlineKeyboardButton("➕ Create Slot", callback_data="create_slot")],
        [InlineKeyboardButton("📋 List Slots", callback_data="admin_list_slots")],
        [InlineKeyboardButton("📤 Export CSV", callback_data="export_csv")],
    ]

    await query.edit_message_text("⚙️ Admin Panel", reply_markup=InlineKeyboardMarkup(keyboard))


# ➕ Create slot
from datetime import datetime, timedelta

# ➕ Create slot
async def create_slot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_text("❌ Unauthorized")
        return

    db = SessionLocal()

    try:
        now = datetime.now()

        start = (now + timedelta(hours=1)).time()
        end = (now + timedelta(hours=2)).time()

        slot = SlotService.create_slot(
            db,
            "Auto Slot",
            now.date(),
            start,
            end,
            2
        )

        await query.edit_message_text(f"✅ Slot created (ID: {slot.id})")

    except Exception as e:
        await query.edit_message_text(f"❌ {str(e)}")

    finally:
        db.close()

async def admin_list_slots(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_text("❌ Unauthorized")
        return

    db = SessionLocal()

    try:
        slots = SlotService.list_slots(db)

        if not slots:
            await query.edit_message_text("No slots found")
            return

        keyboard = []

        for s in slots:
            text = f"{s.date} {s.start_time}-{s.end_time} (ID: {s.id})"

            keyboard.append([
                InlineKeyboardButton(text, callback_data="ignore"),
                InlineKeyboardButton("❌ Cancel", callback_data=f"cancel_slot_{s.id}")
            ])

        await query.edit_message_text(
            "📋 Slots:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    finally:
        db.close()


# ❌ Cancel slot
async def cancel_slot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_text("❌ Unauthorized")
        return

    slot_id = int(query.data.split("_")[2])
    db = SessionLocal()

    try:
        slot = SlotService.cancel_slot(db, slot_id)

        for b in slot.bookings:
            try:
                await context.bot.send_message(
                    chat_id=b.telegram_user_id,
                    text=f"❌ Your slot {slot.id} has been cancelled"
                )
            except:
                pass

        await query.edit_message_text("✅ Slot cancelled")
    except Exception as e:
        await query.edit_message_text(f"❌ {str(e)}")
    finally:
        db.close()


# 📤 Export CSV
async def export_csv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_text("❌ Unauthorized")
        return

    db = SessionLocal()
    try:
        bookings = db.query(Booking).all()

        filename = "bookings.csv"
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Booking ID", "Slot ID", "User", "Status"])

            for b in bookings:
                writer.writerow([b.id, b.slot_id, b.name, b.status])

        await context.bot.send_document(
            chat_id=query.from_user.id,
            document=open(filename, "rb")
        )
    finally:
        db.close()
    
    # ❌ Cancel booking (User)
async def cancel_booking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    booking_id = int(query.data.split("_")[2])
    user = query.from_user

    db = SessionLocal()

    try:
        BookingService.cancel_booking(db, booking_id, user.id)
        await query.edit_message_text("✅ Booking cancelled")

    except Exception as e:
        await query.edit_message_text(f"❌ {str(e)}")

    finally:
        db.close()