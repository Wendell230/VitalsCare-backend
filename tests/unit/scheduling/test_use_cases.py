"""
Unit tests for use cases using in-memory repository stubs.
No database — domain logic only.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from unittest.mock import MagicMock

import pytest

from modules.scheduling.application.dtos import (
    CancelAppointmentCommand,
    ListDoctorAgendaQuery,
    ScheduleAppointmentCommand,
)
from modules.scheduling.application.use_cases.cancel_appointment import CancelAppointmentUseCase
from modules.scheduling.application.use_cases.list_doctor_agenda import ListDoctorAgendaUseCase
from modules.scheduling.application.use_cases.schedule_appointment import ScheduleAppointmentUseCase
from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.exceptions import (
    AppointmentConflictError,
    AppointmentNotFoundError,
    DoctorNotAvailableError,
    DoctorNotFoundError,
    PatientNotFoundError,
)
from modules.scheduling.domain.value_objects import AppointmentStatus, TimeSlot


pytestmark = pytest.mark.unit


def _make_schedule_uc(
    doctor: Doctor | None = None,
    patient: Patient | None = None,
    existing: list[Appointment] | None = None,
) -> ScheduleAppointmentUseCase:
    appt_repo = MagicMock()
    appt_repo.find_conflicting.return_value = existing or []

    doctor_repo = MagicMock()
    doctor_repo.find_by_id.return_value = doctor

    patient_repo = MagicMock()
    patient_repo.find_by_id.return_value = patient

    return ScheduleAppointmentUseCase(
        appointment_repo=appt_repo,
        doctor_repo=doctor_repo,
        patient_repo=patient_repo,
    )


class TestScheduleAppointmentUseCase:
    def test_schedules_successfully(
        self, doctor: Doctor, patient: Patient, monday_slot: TimeSlot
    ) -> None:
        uc = _make_schedule_uc(doctor=doctor, patient=patient)
        cmd = ScheduleAppointmentCommand(
            doctor_id=doctor.id,
            patient_id=patient.id,
            start_time=monday_slot.start,
            end_time=monday_slot.end,
        )
        dto = uc.execute(cmd)
        assert dto.status == AppointmentStatus.SCHEDULED.value
        assert dto.doctor_id == doctor.id
        assert dto.patient_id == patient.id

    def test_raises_when_doctor_not_found(
        self, patient: Patient, monday_slot: TimeSlot
    ) -> None:
        uc = _make_schedule_uc(doctor=None, patient=patient)
        cmd = ScheduleAppointmentCommand(
            doctor_id=uuid.uuid4(),
            patient_id=patient.id,
            start_time=monday_slot.start,
            end_time=monday_slot.end,
        )
        with pytest.raises(DoctorNotFoundError):
            uc.execute(cmd)

    def test_raises_when_patient_not_found(
        self, doctor: Doctor, monday_slot: TimeSlot
    ) -> None:
        uc = _make_schedule_uc(doctor=doctor, patient=None)
        cmd = ScheduleAppointmentCommand(
            doctor_id=doctor.id,
            patient_id=uuid.uuid4(),
            start_time=monday_slot.start,
            end_time=monday_slot.end,
        )
        with pytest.raises(PatientNotFoundError):
            uc.execute(cmd)

    def test_raises_when_doctor_not_available(
        self, doctor: Doctor, patient: Patient
    ) -> None:
        uc = _make_schedule_uc(doctor=doctor, patient=patient)
        cmd = ScheduleAppointmentCommand(
            doctor_id=doctor.id,
            patient_id=patient.id,
            start_time=datetime(2026, 6, 22, 20, 0, tzinfo=timezone.utc),  # after hours
            end_time=datetime(2026, 6, 22, 21, 0, tzinfo=timezone.utc),
        )
        with pytest.raises(DoctorNotAvailableError):
            uc.execute(cmd)

    def test_raises_on_scheduling_conflict(
        self,
        doctor: Doctor,
        patient: Patient,
        monday_slot: TimeSlot,
        scheduled_appointment: Appointment,
    ) -> None:
        uc = _make_schedule_uc(
            doctor=doctor, patient=patient, existing=[scheduled_appointment]
        )
        cmd = ScheduleAppointmentCommand(
            doctor_id=doctor.id,
            patient_id=patient.id,
            start_time=monday_slot.start,
            end_time=monday_slot.end,
        )
        with pytest.raises(AppointmentConflictError):
            uc.execute(cmd)


class TestCancelAppointmentUseCase:
    def test_cancels_successfully(self, scheduled_appointment: Appointment) -> None:
        appt_repo = MagicMock()
        appt_repo.find_by_id.return_value = scheduled_appointment

        uc = CancelAppointmentUseCase(appointment_repo=appt_repo)
        cmd = CancelAppointmentCommand(
            appointment_id=scheduled_appointment.id, reason="Changed mind"
        )
        dto = uc.execute(cmd)
        assert dto.status == AppointmentStatus.CANCELLED.value
        assert dto.cancellation_reason == "Changed mind"

    def test_raises_when_not_found(self) -> None:
        appt_repo = MagicMock()
        appt_repo.find_by_id.return_value = None

        uc = CancelAppointmentUseCase(appointment_repo=appt_repo)
        cmd = CancelAppointmentCommand(appointment_id=uuid.uuid4())
        with pytest.raises(AppointmentNotFoundError):
            uc.execute(cmd)


class TestListDoctorAgendaUseCase:
    def test_returns_appointments(
        self, doctor: Doctor, scheduled_appointment: Appointment
    ) -> None:
        appt_repo = MagicMock()
        appt_repo.find_by_doctor_and_date.return_value = [scheduled_appointment]

        doctor_repo = MagicMock()
        doctor_repo.find_by_id.return_value = doctor

        uc = ListDoctorAgendaUseCase(appointment_repo=appt_repo, doctor_repo=doctor_repo)
        query = ListDoctorAgendaQuery(doctor_id=doctor.id, date=date(2026, 6, 22))
        dtos = uc.execute(query)
        assert len(dtos) == 1
        assert dtos[0].id == scheduled_appointment.id

    def test_raises_when_doctor_not_found(self) -> None:
        appt_repo = MagicMock()
        doctor_repo = MagicMock()
        doctor_repo.find_by_id.return_value = None

        uc = ListDoctorAgendaUseCase(appointment_repo=appt_repo, doctor_repo=doctor_repo)
        with pytest.raises(DoctorNotFoundError):
            uc.execute(ListDoctorAgendaQuery(doctor_id=uuid.uuid4(), date=date(2026, 6, 22)))
