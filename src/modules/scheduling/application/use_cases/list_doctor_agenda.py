from __future__ import annotations

from modules.scheduling.application.dtos import AppointmentDTO, ListDoctorAgendaQuery
from modules.scheduling.domain.entities import Appointment
from modules.scheduling.domain.exceptions import DoctorNotFoundError
from modules.scheduling.domain.repositories import AppointmentRepository, DoctorRepository


class ListDoctorAgendaUseCase:
    def __init__(
        self,
        appointment_repo: AppointmentRepository,
        doctor_repo: DoctorRepository,
    ) -> None:
        self._appointment_repo = appointment_repo
        self._doctor_repo = doctor_repo

    def execute(self, query: ListDoctorAgendaQuery) -> list[AppointmentDTO]:
        doctor = self._doctor_repo.find_by_id(query.doctor_id)
        if doctor is None:
            raise DoctorNotFoundError(f"Doctor {query.doctor_id} not found.")

        appointments = self._appointment_repo.find_by_doctor_and_date(
            doctor_id=query.doctor_id,
            date=query.date,
        )
        return [_to_dto(a) for a in appointments]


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
