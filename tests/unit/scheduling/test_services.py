"""
Unit tests for SchedulingConflictService — no database required.
This is the most critical domain rule: no overlapping appointments.
"""

import pytest
from datetime import datetime, timezone

from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.exceptions import (
    AppointmentConflictError,
    DoctorNotAvailableError,
)
from modules.scheduling.domain.services import SchedulingConflictService
from modules.scheduling.domain.value_objects import TimeSlot


pytestmark = pytest.mark.unit


class TestSchedulingConflictService:
    def test_no_conflict_with_empty_schedule(self, monday_slot: TimeSlot) -> None:
        SchedulingConflictService.assert_no_conflict([], monday_slot)

    def test_raises_on_overlapping_appointment(
        self, scheduled_appointment: Appointment, monday_slot: TimeSlot
    ) -> None:
        with pytest.raises(AppointmentConflictError):
            SchedulingConflictService.assert_no_conflict(
                [scheduled_appointment], monday_slot
            )

    def test_no_conflict_with_adjacent_appointments(
        self, doctor: Doctor, patient: Patient
    ) -> None:
        slot_a = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        slot_b = TimeSlot(
            start=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 11, 0, tzinfo=timezone.utc),
        )
        existing = Appointment.schedule(
            doctor_id=doctor.id, patient_id=patient.id, time_slot=slot_a
        )
        # Should NOT raise — adjacent slots don't overlap
        SchedulingConflictService.assert_no_conflict([existing], slot_b)

    def test_partial_overlap_raises(self, doctor: Doctor, patient: Patient) -> None:
        slot_a = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 30, tzinfo=timezone.utc),
        )
        slot_b = TimeSlot(
            start=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 11, 0, tzinfo=timezone.utc),
        )
        existing = Appointment.schedule(
            doctor_id=doctor.id, patient_id=patient.id, time_slot=slot_a
        )
        with pytest.raises(AppointmentConflictError):
            SchedulingConflictService.assert_no_conflict([existing], slot_b)

    def test_assert_within_availability_passes(
        self, doctor: Doctor, monday_slot: TimeSlot
    ) -> None:
        SchedulingConflictService.assert_within_availability(doctor, monday_slot)

    def test_assert_within_availability_fails_outside_window(
        self, doctor: Doctor
    ) -> None:
        evening_slot = TimeSlot(
            start=datetime(2026, 6, 22, 20, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 21, 0, tzinfo=timezone.utc),
        )
        with pytest.raises(DoctorNotAvailableError):
            SchedulingConflictService.assert_within_availability(doctor, evening_slot)

    def test_assert_within_availability_fails_on_wrong_day(
        self, doctor: Doctor
    ) -> None:
        tuesday_slot = TimeSlot(
            start=datetime(2026, 6, 23, 9, 0, tzinfo=timezone.utc),  # Tuesday
            end=datetime(2026, 6, 23, 10, 0, tzinfo=timezone.utc),
        )
        with pytest.raises(DoctorNotAvailableError):
            SchedulingConflictService.assert_within_availability(doctor, tuesday_slot)
