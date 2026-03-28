from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from db.models import Booking, BookingStatus, Slot, SlotStatus


class BookingService:

    @staticmethod
    def book_slot(db: Session, slot_id: int, user_id: int, name: str):
        try:
            # 🔒 Start transaction
            slot = db.query(Slot).filter(Slot.id == slot_id).with_for_update().first()

            if not slot:
                raise ValueError("Slot not found")

            if slot.status == SlotStatus.CANCELLED:
                raise ValueError("Slot is cancelled")

            # ❌ Check capacity
            booked_count = db.query(func.count(Booking.id)).filter(
                Booking.slot_id == slot_id,
                Booking.status == BookingStatus.CONFIRMED
            ).scalar()

            if booked_count >= slot.capacity:
                raise ValueError("Slot is sold out")

            # ✅ Create booking
            booking = Booking(
                slot_id=slot_id,
                telegram_user_id=user_id,
                name=name
            )

            db.add(booking)
            db.commit()
            db.refresh(booking)

            return booking

        except IntegrityError:
            db.rollback()
            raise ValueError("You already booked this slot")
    
    
    @staticmethod
    def cancel_booking(db: Session, booking_id: int, user_id: int):
        booking = db.query(Booking).filter(
            Booking.id == booking_id,
            Booking.telegram_user_id == user_id
        ).first()

        if not booking:
            raise ValueError("Booking not found")

        if booking.status == BookingStatus.CANCELLED:
            raise ValueError("Booking already cancelled")

        booking.status = BookingStatus.CANCELLED
        db.commit()

        return booking
    
    @staticmethod
    def get_user_bookings(db: Session, user_id: int):
        return db.query(Booking).filter(
            Booking.telegram_user_id == user_id,
            Booking.status == BookingStatus.CONFIRMED
        ).all()