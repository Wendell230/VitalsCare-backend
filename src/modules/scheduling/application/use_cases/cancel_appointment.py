from __future__ import annotations

from modules.scheduling.application.dtos import AppointmentDTO, CancelAppointmentCommand
from modules.scheduling.domain.entities import Appointment
from modules.scheduling.domain.exceptions import AppointmentNotFoundError
from modules.scheduling.domain.repositories import AppointmentRepository


class CancelAppointmentUseCase:
    def __init__(self, appointment_repo: AppointmentRepository) -> None:
        self._appointment_repo = appointment_repo

    def execute(self, command: CancelAppointmentCommand) -> AppointmentDTO:
        appointment = self._appointment_repo.find_by_id(command.appointment_id)
        if appointment is None:
            raise AppointmentNotFoundError(
                f"Appointment {command.appointment_id} not found."
            )

        appointment.cancel(reason=command.reason)
        self._appointment_repo.save(appointment)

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
