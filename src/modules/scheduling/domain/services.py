"""
Domain services — stateless logic that doesn't belong to a single entity.
Pattern: Domain Service for cross-entity invariants.
"""

from __future__ import annotations

from modules.scheduling.domain.entities import Appointment, Doctor
from modules.scheduling.domain.exceptions import (
    AppointmentConflictError,
    DoctorNotAvailableError,
)
from modules.scheduling.domain.value_objects import TimeSlot


class SchedulingConflictService:
    """
    Enforces the two core scheduling invariants:
      1. No overlapping appointments for the same doctor.
      2. Appointment must fit inside the doctor's availability window.

    Kept as a domain service (not on Appointment) because it requires
    knowledge of the doctor's existing agenda — cross-aggregate.
    """

    @staticmethod
    def assert_no_conflict(
        existing_appointments: list[Appointment],
        new_slot: TimeSlot,
    ) -> None:
        for appt in existing_appointments:
            if appt.time_slot.overlaps(new_slot):
                raise AppointmentConflictError(
                    f"Time slot conflicts with existing appointment {appt.id} "
                    f"({appt.time_slot.start.isoformat()} – {appt.time_slot.end.isoformat()})."
                )

    @staticmethod
    def assert_within_availability(doctor: Doctor, slot: TimeSlot) -> None:
        if not doctor.is_available_for(slot):
            raise DoctorNotAvailableError(
                f"Doctor '{doctor.name}' is not available for the requested time slot."
            )
