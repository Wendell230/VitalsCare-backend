"""
Concrete repository implementations (adapters).
Only this layer touches Django ORM — domain stays clean.
Pattern: Repository (infrastructure side of the port).
"""

from __future__ import annotations

import uuid
from datetime import date

from modules.scheduling.domain.entities import Appointment, Doctor, Patient
from modules.scheduling.domain.repositories import (
    AppointmentRepository,
    DoctorRepository,
    PatientRepository,
)
from modules.scheduling.domain.value_objects import AppointmentStatus
from modules.scheduling.infrastructure.mappers import (
    AppointmentMapper,
    DoctorMapper,
    PatientMapper,
)
from modules.scheduling.infrastructure.models import (
    AppointmentModel,
    DoctorAvailabilityModel,
    DoctorModel,
    PatientModel,
)


class DjangoAppointmentRepository(AppointmentRepository):
    def save(self, appointment: Appointment) -> None:
        model = AppointmentMapper.to_model(appointment)
        AppointmentModel.objects.update_or_create(
            id=model.id,
            defaults={
                "doctor_id": model.doctor_id,
                "patient_id": model.patient_id,
                "start_time": model.start_time,
                "end_time": model.end_time,
                "status": model.status,
                "cancellation_reason": model.cancellation_reason,
            },
        )

    def find_by_id(self, appointment_id: uuid.UUID) -> Appointment | None:
        try:
            model = AppointmentModel.objects.get(id=appointment_id)
            return AppointmentMapper.to_entity(model)
        except AppointmentModel.DoesNotExist:
            return None

    def find_by_doctor_and_date(
        self, doctor_id: uuid.UUID, date: date
    ) -> list[Appointment]:
        models = AppointmentModel.objects.filter(
            doctor_id=doctor_id,
            start_time__date=date,
        ).exclude(status=AppointmentStatus.CANCELLED.value)
        return [AppointmentMapper.to_entity(m) for m in models]

    def find_conflicting(
        self, doctor_id: uuid.UUID, start: str, end: str
    ) -> list[Appointment]:
        """Returns SCHEDULED appointments that overlap with [start, end)."""
        models = AppointmentModel.objects.filter(
            doctor_id=doctor_id,
            status=AppointmentStatus.SCHEDULED.value,
            start_time__lt=end,
            end_time__gt=start,
        )
        return [AppointmentMapper.to_entity(m) for m in models]


class DjangoDoctorRepository(DoctorRepository):
    def save(self, doctor: Doctor) -> None:
        model = DoctorMapper.to_model(doctor)
        DoctorModel.objects.update_or_create(
            id=model.id,
            defaults={"name": model.name, "crm": model.crm, "specialty": model.specialty},
        )
        DoctorAvailabilityModel.objects.filter(doctor_id=doctor.id).delete()
        avail_models = DoctorMapper.to_availability_models(doctor, model)
        DoctorAvailabilityModel.objects.bulk_create(avail_models)

    def find_by_id(self, doctor_id: uuid.UUID) -> Doctor | None:
        try:
            model = DoctorModel.objects.prefetch_related("availability_windows").get(
                id=doctor_id
            )
            return DoctorMapper.to_entity(model)
        except DoctorModel.DoesNotExist:
            return None


class DjangoPatientRepository(PatientRepository):
    def save(self, patient: Patient) -> None:
        model = PatientMapper.to_model(patient)
        PatientModel.objects.update_or_create(
            id=model.id,
            defaults={
                "name": model.name,
                "cpf": model.cpf,
                "birth_date": model.birth_date,
                "phone": model.phone,
            },
        )

    def find_by_id(self, patient_id: uuid.UUID) -> Patient | None:
        try:
            model = PatientModel.objects.get(id=patient_id)
            return PatientMapper.to_entity(model)
        except PatientModel.DoesNotExist:
            return None
