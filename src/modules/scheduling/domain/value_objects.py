"""
Domain value objects for scheduling — zero Django imports.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass
from datetime import datetime

from shared.domain.exceptions import ValidationException
from shared.domain.value_objects import ValueObject


class AppointmentStatus(str, enum.Enum):
    """
    Models the appointment lifecycle as a value object / enum.
    Transitions: SCHEDULED → CANCELLED | COMPLETED
    """

    SCHEDULED = "SCHEDULED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"


@dataclass(frozen=True)
class TimeSlot(ValueObject):
    """
    Immutable time window. Enforces start < end at construction.
    Equality and overlap detection are structural.
    """

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        if self.start >= self.end:
            raise ValidationException(
                f"TimeSlot start must be before end. Got start={self.start}, end={self.end}"
            )

    def overlaps(self, other: "TimeSlot") -> bool:
        """Returns True when self and other share any instant (exclusive endpoints)."""
        return self.start < other.end and other.start < self.end

    def duration_minutes(self) -> int:
        return int((self.end - self.start).total_seconds() / 60)


@dataclass(frozen=True)
class AvailabilityWindow(ValueObject):
    """
    Represents a doctor's availability block on a given weekday.
    weekday: 0 = Monday … 6 = Sunday  (matches datetime.weekday())
    """

    weekday: int
    start_hour: int
    start_minute: int
    end_hour: int
    end_minute: int

    def __post_init__(self) -> None:
        if not (0 <= self.weekday <= 6):
            raise ValidationException(f"weekday must be 0-6, got {self.weekday}")
        start = self.start_hour * 60 + self.start_minute
        end = self.end_hour * 60 + self.end_minute
        if start >= end:
            raise ValidationException("Availability window start must be before end.")

    def contains_slot(self, slot: TimeSlot) -> bool:
        """Returns True when slot fits entirely inside this availability window."""
        if slot.start.weekday() != self.weekday:
            return False
        slot_start_minutes = slot.start.hour * 60 + slot.start.minute
        slot_end_minutes = slot.end.hour * 60 + slot.end.minute
        window_start = self.start_hour * 60 + self.start_minute
        window_end = self.end_hour * 60 + self.end_minute
        return slot_start_minutes >= window_start and slot_end_minutes <= window_end
