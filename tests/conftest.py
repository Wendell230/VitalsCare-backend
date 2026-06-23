"""
Root conftest — shared fixtures across unit and integration tests.
"""

import uuid
from datetime import date, datetime, timezone

import pytest

from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.value_objects import (
    AppointmentStatus,
    AvailabilityWindow,
    TimeSlot,
)


# ── Domain object helpers ────────────────────────────────────────────────────

@pytest.fixture
def monday_availability() -> AvailabilityWindow:
    """Monday 8:00–18:00."""
    return AvailabilityWindow(
        weekday=0,
        start_hour=8,
        start_minute=0,
        end_hour=18,
        end_minute=0,
    )


@pytest.fixture
def doctor(monday_availability: AvailabilityWindow) -> Doctor:
    return Doctor.create(
        id=uuid.uuid4(),
        name="Dr. Ana Souza",
        crm="CRM-SP-12345",
        specialty="Cardiology",
        availability_windows=[monday_availability],
    )


@pytest.fixture
def patient() -> Patient:
    return Patient.create(
        id=uuid.uuid4(),
        name="João da Silva",
        cpf="12345678901",
        birth_date=date(1990, 5, 15),
        phone="11999999999",
    )


@pytest.fixture
def monday_slot() -> TimeSlot:
    """A valid Monday 09:00–10:00 slot (UTC, date chosen so weekday==0)."""
    # 2026-06-22 is a Monday
    return TimeSlot(
        start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
        end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
    )


@pytest.fixture
def scheduled_appointment(doctor: Doctor, patient: Patient, monday_slot: TimeSlot) -> Appointment:
    return Appointment.schedule(
        doctor_id=doctor.id,
        patient_id=patient.id,
        time_slot=monday_slot,
    )
