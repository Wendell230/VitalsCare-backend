"""Unit tests for scheduling entities — no database required."""

import pytest
from datetime import date, datetime, timezone

from shared.domain.exceptions import DomainException, ValidationException
from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.events import AppointmentCancelled, AppointmentScheduled
from modules.scheduling.domain.value_objects import AppointmentStatus, TimeSlot


pytestmark = pytest.mark.unit


class TestDoctor:
    def test_create_valid_doctor(self) -> None:
        doctor = Doctor.create(name="Dr. Ana", crm="CRM-SP-001", specialty="Cardiology")
        assert doctor.name == "Dr. Ana"
        assert doctor.crm == "CRM-SP-001"

    def test_empty_name_raises(self) -> None:
        with pytest.raises(ValidationException):
            Doctor.create(name="  ", crm="CRM-SP-001", specialty="Cardiology")

    def test_empty_crm_raises(self) -> None:
        with pytest.raises(ValidationException):
            Doctor.create(name="Dr. Ana", crm="  ", specialty="Cardiology")


class TestPatient:
    def test_create_valid_patient(self) -> None:
        patient = Patient.create(
            name="João Silva",
            cpf="12345678901",
            birth_date=date(1990, 1, 1),
            phone="11999999999",
        )
        assert patient.name == "João Silva"

    def test_invalid_cpf_raises(self) -> None:
        with pytest.raises(ValidationException, match="CPF"):
            Patient.create(
                name="João",
                cpf="123",
                birth_date=date(1990, 1, 1),
                phone="11999999999",
            )


class TestAppointment:
    def test_schedule_creates_appointment_with_event(
        self, doctor: Doctor, patient: Patient, monday_slot: TimeSlot
    ) -> None:
        appt = Appointment.schedule(
            doctor_id=doctor.id,
            patient_id=patient.id,
            time_slot=monday_slot,
        )
        assert appt.status == AppointmentStatus.SCHEDULED
        events = appt.pull_events()
        assert len(events) == 1
        assert isinstance(events[0], AppointmentScheduled)

    def test_pull_events_drains_list(
        self, doctor: Doctor, patient: Patient, monday_slot: TimeSlot
    ) -> None:
        appt = Appointment.schedule(
            doctor_id=doctor.id, patient_id=patient.id, time_slot=monday_slot
        )
        appt.pull_events()
        assert appt.pull_events() == []

    def test_cancel_changes_status_and_emits_event(
        self, scheduled_appointment: Appointment
    ) -> None:
        scheduled_appointment.pull_events()  # clear schedule event
        scheduled_appointment.cancel(reason="Patient requested")
        assert scheduled_appointment.status == AppointmentStatus.CANCELLED
        assert scheduled_appointment.cancellation_reason == "Patient requested"
        events = scheduled_appointment.pull_events()
        assert len(events) == 1
        assert isinstance(events[0], AppointmentCancelled)

    def test_cancel_already_cancelled_raises(
        self, scheduled_appointment: Appointment
    ) -> None:
        scheduled_appointment.cancel()
        with pytest.raises(DomainException):
            scheduled_appointment.cancel()

    def test_complete_changes_status(self, scheduled_appointment: Appointment) -> None:
        scheduled_appointment.complete()
        assert scheduled_appointment.status == AppointmentStatus.COMPLETED

    def test_complete_already_completed_raises(
        self, scheduled_appointment: Appointment
    ) -> None:
        scheduled_appointment.complete()
        with pytest.raises(DomainException):
            scheduled_appointment.complete()

    def test_doctor_availability_check(
        self, doctor: Doctor, monday_slot: TimeSlot
    ) -> None:
        assert doctor.is_available_for(monday_slot)

    def test_doctor_not_available_outside_window(self, doctor: Doctor) -> None:
        late_slot = TimeSlot(
            start=datetime(2026, 6, 22, 20, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 21, 0, tzinfo=timezone.utc),
        )
        assert not doctor.is_available_for(late_slot)

    def test_appointment_equality_by_id(
        self, doctor: Doctor, patient: Patient, monday_slot: TimeSlot
    ) -> None:
        import uuid
        shared_id = uuid.uuid4()
        a = Appointment.schedule(
            doctor_id=doctor.id, patient_id=patient.id, time_slot=monday_slot, id=shared_id
        )
        b = Appointment.schedule(
            doctor_id=doctor.id, patient_id=patient.id, time_slot=monday_slot, id=shared_id
        )
        assert a == b
