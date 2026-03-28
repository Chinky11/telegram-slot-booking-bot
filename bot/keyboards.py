from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu(is_admin=False):
    keyboard = [
        [InlineKeyboardButton("📅 Book Slot", callback_data="book_slot")],
        [InlineKeyboardButton("📖 My Bookings", callback_data="my_bookings")],
        [InlineKeyboardButton("❓ Help", callback_data="help")]
    ]

    if is_admin:
        keyboard.append([
            InlineKeyboardButton("⚙️ Admin Panel", callback_data="admin_panel")
        ])

    return InlineKeyboardMarkup(keyboard)


def slots_keyboard(slots):
    keyboard = []

    for slot in slots:
        text = f"{slot.date} {slot.start_time}-{slot.end_time} ({slot.capacity})"
        keyboard.append([
            InlineKeyboardButton(text, callback_data=f"slot_{slot.id}")
        ])

    return InlineKeyboardMarkup(keyboard)