from sqlalchemy import Column, Integer, String, Date, Time, DateTime, Enum, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from db.session import Base


class SlotStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"


class BookingStatus(str, enum.Enum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class Slot(Base):
    __tablename__ = "slots"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=True)
    date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    capacity = Column(Integer, nullable=False)
    status = Column(Enum(SlotStatus), default=SlotStatus.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    bookings = relationship("Booking", back_populates="slot")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    telegram_user_id = Column(Integer, nullable=False)
    name = Column(String, nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.CONFIRMED)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    slot = relationship("Slot", back_populates="bookings")

    # 🔥 IMPORTANT: Prevent duplicate booking
    __table_args__ = (
        UniqueConstraint("slot_id", "telegram_user_id", name="unique_user_slot"),
    )