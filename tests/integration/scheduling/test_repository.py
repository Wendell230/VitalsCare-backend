"""
Integration tests for Django repository implementations.
Requires live PostgreSQL. Run with: pytest -m integration
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

import pytest

from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.value_objects import (
    AppointmentStatus,
    AvailabilityWindow,
    TimeSlot,
)
from modules.scheduling.infrastructure.repositories import (
    DjangoAppointmentRepository,
    DjangoDoctorRepository,
    DjangoPatientRepository,
)
from tests.factories import (
    AppointmentModelFactory,
    DoctorModelFactory,
    PatientModelFactory,
)

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


@pytest.fixture
def doctor_repo() -> DjangoDoctorRepository:
    return DjangoDoctorRepository()


@pytest.fixture
def patient_repo() -> DjangoPatientRepository:
    return DjangoPatientRepository()


@pytest.fixture
def appt_repo() -> DjangoAppointmentRepository:
    return DjangoAppointmentRepository()


@pytest.fixture
def saved_doctor(doctor_repo: DjangoDoctorRepository) -> Doctor:
    doctor = Doctor.create(
        name="Dr. Integration",
        crm="CRM-SP-99999",
        specialty="Cardiology",
        availability_windows=[
            AvailabilityWindow(
                weekday=0, start_hour=8, start_minute=0, end_hour=18, end_minute=0
            )
        ],
    )
    doctor_repo.save(doctor)
    return doctor


@pytest.fixture
def saved_patient(patient_repo: DjangoPatientRepository) -> Patient:
    patient = Patient.create(
        name="Integration Patient",
        cpf="98765432100",
        birth_date=date(1985, 3, 20),
        phone="11988888888",
    )
    patient_repo.save(patient)
    return patient


class TestDoctorRepository:
    def test_save_and_find_doctor(self, doctor_repo: DjangoDoctorRepository) -> None:
        doctor = Doctor.create(
            name="Dr. Save Test",
            crm="CRM-SP-11111",
            specialty="Neurology",
            availability_windows=[
                AvailabilityWindow(
                    weekday=1, start_hour=9, start_minute=0, end_hour=17, end_minute=0
                )
            ],
        )
        doctor_repo.save(doctor)
        found = doctor_repo.find_by_id(doctor.id)
        assert found is not None
        assert found.name == "Dr. Save Test"
        assert len(found.availability_windows) == 1
        assert found.availability_windows[0].weekday == 1

    def test_find_nonexistent_returns_none(
        self, doctor_repo: DjangoDoctorRepository
    ) -> None:
        assert doctor_repo.find_by_id(uuid.uuid4()) is None

    def test_save_updates_existing_doctor(
        self, doctor_repo: DjangoDoctorRepository, saved_doctor: Doctor
    ) -> None:
        saved_doctor.name = "Dr. Updated"
        doctor_repo.save(saved_doctor)
        found = doctor_repo.find_by_id(saved_doctor.id)
        assert found is not None
        assert found.name == "Dr. Updated"


class TestPatientRepository:
    def test_save_and_find_patient(self, patient_repo: DjangoPatientRepository) -> None:
        patient = Patient.create(
            name="Test Patient",
            cpf="11122233300",
            birth_date=date(2000, 6, 15),
            phone="11977777777",
        )
        patient_repo.save(patient)
        found = patient_repo.find_by_id(patient.id)
        assert found is not None
        assert found.cpf == "11122233300"

    def test_find_nonexistent_returns_none(
        self, patient_repo: DjangoPatientRepository
    ) -> None:
        assert patient_repo.find_by_id(uuid.uuid4()) is None


class TestAppointmentRepository:
    def test_save_and_find_appointment(
        self,
        appt_repo: DjangoAppointmentRepository,
        saved_doctor: Doctor,
        saved_patient: Patient,
    ) -> None:
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        appt = Appointment.schedule(
            doctor_id=saved_doctor.id,
            patient_id=saved_patient.id,
            time_slot=slot,
        )
        appt_repo.save(appt)

        found = appt_repo.find_by_id(appt.id)
        assert found is not None
        assert found.doctor_id == saved_doctor.id
        assert found.status == AppointmentStatus.SCHEDULED

    def test_find_by_doctor_and_date(
        self,
        appt_repo: DjangoAppointmentRepository,
        saved_doctor: Doctor,
        saved_patient: Patient,
    ) -> None:
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 11, 0, tzinfo=timezone.utc),
        )
        appt = Appointment.schedule(
            doctor_id=saved_doctor.id, patient_id=saved_patient.id, time_slot=slot
        )
        appt_repo.save(appt)

        results = appt_repo.find_by_doctor_and_date(
            doctor_id=saved_doctor.id, date=date(2026, 6, 22)
        )
        assert any(r.id == appt.id for r in results)

    def test_find_conflicting_returns_overlapping(
        self,
        appt_repo: DjangoAppointmentRepository,
        saved_doctor: Doctor,
        saved_patient: Patient,
    ) -> None:
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 14, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 15, 0, tzinfo=timezone.utc),
        )
        appt = Appointment.schedule(
            doctor_id=saved_doctor.id, patient_id=saved_patient.id, time_slot=slot
        )
        appt_repo.save(appt)

        conflicts = appt_repo.find_conflicting(
            doctor_id=saved_doctor.id,
            start=datetime(2026, 6, 22, 14, 30, tzinfo=timezone.utc).isoformat(),
            end=datetime(2026, 6, 22, 15, 30, tzinfo=timezone.utc).isoformat(),
        )
        assert len(conflicts) == 1

    def test_cancel_appointment_persists(
        self,
        appt_repo: DjangoAppointmentRepository,
        saved_doctor: Doctor,
        saved_patient: Patient,
    ) -> None:
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 15, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 16, 0, tzinfo=timezone.utc),
        )
        appt = Appointment.schedule(
            doctor_id=saved_doctor.id, patient_id=saved_patient.id, time_slot=slot
        )
        appt_repo.save(appt)
        appt.cancel(reason="No show")
        appt_repo.save(appt)

        found = appt_repo.find_by_id(appt.id)
        assert found is not None
        assert found.status == AppointmentStatus.CANCELLED
        assert found.cancellation_reason == "No show"
