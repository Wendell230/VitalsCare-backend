"""
factory_boy factories for both domain entities and ORM models.
Pattern: Factory (centralised object creation for tests).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

import factory
from factory import LazyFunction, SubFactory

from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.value_objects import (
    AppointmentStatus,
    AvailabilityWindow,
    TimeSlot,
)
from modules.scheduling.infrastructure.models import (
    AppointmentModel,
    DoctorAvailabilityModel,
    DoctorModel,
    PatientModel,
)


# ── Domain factories (no DB) ─────────────────────────────────────────────────

class AvailabilityWindowFactory(factory.Factory):
    class Meta:
        model = AvailabilityWindow

    weekday = 0  # Monday
    start_hour = 8
    start_minute = 0
    end_hour = 18
    end_minute = 0


class DoctorFactory(factory.Factory):
    class Meta:
        model = Doctor

    id = LazyFunction(uuid.uuid4)
    name = factory.Sequence(lambda n: f"Dr. Doctor {n}")
    crm = factory.Sequence(lambda n: f"CRM-SP-{n:05d}")
    specialty = "General Practice"
    availability_windows = factory.LazyFunction(
        lambda: [AvailabilityWindowFactory()]
    )


class PatientFactory(factory.Factory):
    class Meta:
        model = Patient

    id = LazyFunction(uuid.uuid4)
    name = factory.Sequence(lambda n: f"Patient {n}")
    cpf = factory.Sequence(lambda n: f"{n:011d}")
    birth_date = date(1990, 1, 1)
    phone = "11999999999"


class TimeSlotFactory(factory.Factory):
    class Meta:
        model = TimeSlot

    # 2026-06-22 is Monday
    start = datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc)
    end = datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc)


class AppointmentDomainFactory(factory.Factory):
    class Meta:
        model = Appointment

    id = LazyFunction(uuid.uuid4)
    doctor_id = LazyFunction(uuid.uuid4)
    patient_id = LazyFunction(uuid.uuid4)
    time_slot = factory.SubFactory(TimeSlotFactory)
    status = AppointmentStatus.SCHEDULED
    cancellation_reason = ""


# ── ORM factories (require DB — use in integration tests only) ───────────────

class DoctorModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = DoctorModel

    id = LazyFunction(uuid.uuid4)
    name = factory.Sequence(lambda n: f"Dr. Doctor {n}")
    crm = factory.Sequence(lambda n: f"CRM-SP-{n:05d}")
    specialty = "General Practice"


class PatientModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PatientModel

    id = LazyFunction(uuid.uuid4)
    name = factory.Sequence(lambda n: f"Patient {n}")
    cpf = factory.Sequence(lambda n: f"{n:011d}")
    birth_date = date(1990, 1, 1)
    phone = "11999999999"


class AppointmentModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = AppointmentModel

    id = LazyFunction(uuid.uuid4)
    doctor = SubFactory(DoctorModelFactory)
    patient = SubFactory(PatientModelFactory)
    start_time = datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc)
    end_time = datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc)
    status = "SCHEDULED"
    cancellation_reason = ""
