## Demo Video
https://drive.google.com/file/d/1miD0gladIscGxLrQrBtxUwbIQ-fFUyRn/view?usp=drive_link


# Telegram Slot Booking Bot

## 📌 Overview

A Telegram bot that allows users to book time slots and admins to manage slots efficiently.

---

## ⚙️ Setup

```bash
git clone <repo_url>
cd slot_booking_bot

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Create a `.env` file:

```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_TELEGRAM_IDS=123456789
```

---

## ▶️ Run the Bot

```bash
python main.py
```

---

## 🚀 Features

### 👤 User Features

* View available slots
* Book a slot
* Prevent duplicate bookings
* View personal bookings

### ⚙️ Admin Features

* Create slots
* View all slots
* Cancel slots
* Notify users on cancellation
* Export bookings as CSV

---

## 🧪 Testing

Run tests using:

```bash
python -m pytest
```

### Test Coverage

* Duplicate booking prevention
* Capacity enforcement
* Concurrency handling (SQLite limitation considered)

---

## 🧠 Design Decisions

### Architecture

* `bot/` → Telegram handlers (UI layer)
* `services/` → Business logic (slot & booking services)
* `db/` → Database models and session

---

### Database

* SQLite with SQLAlchemy ORM
* Tables: `slots`, `bookings`
* Unique constraint prevents duplicate booking

---

### Concurrency Handling

* Implemented using database transactions
* SQLite has limitations (no strict row-level locking)
* In production, PostgreSQL would be preferred

---

### Why This Design?

* Clear separation of concerns
* Scalable service-based architecture
* Easy to test and extend

---

## 🎥 Demo

Showcase:

* Booking flow
* Admin panel
* Slot creation
* CSV export

---

## 📌 Future Improvements

* Use PostgreSQL for better concurrency control
* Add user input-based slot creation
* Add pagination and filtering
* Deploy bot on cloud (AWS/Render)

---
