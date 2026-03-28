from sqlalchemy.orm import Session
from datetime import datetime

from db.models import Slot, SlotStatus


class SlotService:

    @staticmethod
    def create_slot(db: Session, title, date, start_time, end_time, capacity):
        # ❌ Prevent past slots
        if date < datetime.now().date():
            raise ValueError("Cannot create slot in the past")

        # ❌ Prevent overlapping slots
        existing_slots = db.query(Slot).filter(
            Slot.date == date,
            Slot.status == SlotStatus.ACTIVE
        ).all()

        for slot in existing_slots:
            if not (end_time <= slot.start_time or start_time >= slot.end_time):
                raise ValueError("Slot overlaps with existing slot")

        # ✅ Create slot
        new_slot = Slot(
            title=title,
            date=date,
            start_time=start_time,
            end_time=end_time,
            capacity=capacity
        )

        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return new_slot

    # 👇 PASTE HERE (same indentation level)
    @staticmethod
    def list_slots(db: Session, date=None):
        query = db.query(Slot).filter(Slot.status == SlotStatus.ACTIVE)

        if date:
            query = query.filter(Slot.date == date)

        return query.order_by(Slot.date, Slot.start_time).all()
    
    @staticmethod
    def get_slot_by_id(db: Session, slot_id: int):
        return db.query(Slot).filter(Slot.id == slot_id).first()
    
    @staticmethod
    def cancel_slot(db: Session, slot_id: int):
        slot = db.query(Slot).filter(Slot.id == slot_id).first()

        if not slot:
            raise ValueError("Slot not found")
        
        if slot.status == SlotStatus.CANCELLED:
            raise ValueError("Slot already cancelled")

        slot.status = SlotStatus.CANCELLED
        db.commit()

        return slot