from db.session import SessionLocal, Base, engine
from db.session import SessionLocal
from bot.services.booking_service import BookingService
from bot.services.slot_service import SlotService
from datetime import date, time
import pytest
import threading

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

# ✅ Create tables before tests run
Base.metadata.create_all(bind=engine)

def test_duplicate_booking():
    db = SessionLocal()

    try:
        # Create slot
        slot = SlotService.create_slot(
            db,
            title="Test Slot",
            date=date.today(),
            start_time=time(10, 0),
            end_time=time(11, 0),
            capacity=2
        )

        # First booking (should succeed)
        BookingService.book_slot(db, slot.id, 1, "User1")

        # Duplicate booking (should fail)
        with pytest.raises(Exception):
            BookingService.book_slot(db, slot.id, 1, "User1")

    finally:
        db.close()
        
def test_capacity_limit():
    db = SessionLocal()

    try:
        slot = SlotService.create_slot(
            db,
            title="Cap Test",
            date=date.today(),
            start_time=time(12, 0),
            end_time=time(13, 0),
            capacity=1
        )

        BookingService.book_slot(db, slot.id, 1, "User1")

        # Second booking should fail
        with pytest.raises(Exception):
            BookingService.book_slot(db, slot.id, 2, "User2")

    finally:
        db.close()


def test_last_seat_concurrency():
    db = SessionLocal()

    slot = SlotService.create_slot(
        db,
        title="Concurrency Test",
        date=date.today(),
        start_time=time(14, 0),
        end_time=time(15, 0),
        capacity=1
    )

    results = []

    def try_booking(user_id):
        local_db = SessionLocal()
        try:
            BookingService.book_slot(local_db, slot.id, user_id, f"User{user_id}")
            results.append("success")
        except:
            results.append("fail")

    t1 = threading.Thread(target=try_booking, args=(1,))
    t2 = threading.Thread(target=try_booking, args=(2,))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert len(results) == 2