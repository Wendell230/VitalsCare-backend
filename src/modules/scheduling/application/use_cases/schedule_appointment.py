"""
Use case: ScheduleAppointment
Orchestrates domain logic — does NOT contain business rules itself.
Pattern: Dependency Injection via constructor (repositories injected).
"""

from __future__ import annotations

from modules.scheduling.application.dtos import AppointmentDTO, ScheduleAppointmentCommand
from modules.scheduling.domain.entities import Appointment
from modules.scheduling.domain.exceptions import DoctorNotFoundError, PatientNotFoundError
from modules.scheduling.domain.repositories import (
    AppointmentRepository,
    DoctorRepository,
    PatientRepository,
)
from modules.scheduling.domain.services import SchedulingConflictService
from modules.scheduling.domain.value_objects import TimeSlot


class ScheduleAppointmentUseCase:
    def __init__(
        self,
        appointment_repo: AppointmentRepository,
        doctor_repo: DoctorRepository,
        patient_repo: PatientRepository,
    ) -> None:
        self._appointment_repo = appointment_repo
        self._doctor_repo = doctor_repo
        self._patient_repo = patient_repo

    def execute(self, command: ScheduleAppointmentCommand) -> AppointmentDTO:
        doctor = self._doctor_repo.find_by_id(command.doctor_id)
        if doctor is None:
            raise DoctorNotFoundError(f"Doctor {command.doctor_id} not found.")

        patient = self._patient_repo.find_by_id(command.patient_id)
        if patient is None:
            raise PatientNotFoundError(f"Patient {command.patient_id} not found.")

        slot = TimeSlot(start=command.start_time, end=command.end_time)

        # Domain rules enforced by domain service
        SchedulingConflictService.assert_within_availability(doctor, slot)

        existing = self._appointment_repo.find_conflicting(
            doctor_id=command.doctor_id,
            start=command.start_time.isoformat(),
            end=command.end_time.isoformat(),
        )
        SchedulingConflictService.assert_no_conflict(existing, slot)

        appointment = Appointment.schedule(
            doctor_id=command.doctor_id,
            patient_id=command.patient_id,
            time_slot=slot,
        )
        self._appointment_repo.save(appointment)

        # Events are recorded on the entity — delivery (SQS) wired later
        _ = appointment.pull_events()

        return _to_dto(appointment)


def _to_dto(appt: Appointment) -> AppointmentDTO:
    return AppointmentDTO(
        id=appt.id,
        doctor_id=appt.doctor_id,
        patient_id=appt.patient_id,
        start_time=appt.time_slot.start,
        end_time=appt.time_slot.end,
        status=appt.status.value,
        cancellation_reason=appt.cancellation_reason,
    )
