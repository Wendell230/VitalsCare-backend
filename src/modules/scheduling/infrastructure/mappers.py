"""
Mappers: translate between Django ORM models and domain entities.
This is the only layer allowed to know about both sides simultaneously.
"""

from __future__ import annotations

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


class DoctorMapper:
    @staticmethod
    def to_entity(model: DoctorModel) -> Doctor:
        windows = [
            AvailabilityWindow(
                weekday=w.weekday,
                start_hour=w.start_hour,
                start_minute=w.start_minute,
                end_hour=w.end_hour,
                end_minute=w.end_minute,
            )
            for w in model.availability_windows.all()
        ]
        return Doctor(
            id=model.id,
            name=model.name,
            crm=model.crm,
            specialty=model.specialty,
            availability_windows=windows,
        )

    @staticmethod
    def to_model(entity: Doctor) -> DoctorModel:
        return DoctorModel(
            id=entity.id,
            name=entity.name,
            crm=entity.crm,
            specialty=entity.specialty,
        )

    @staticmethod
    def to_availability_models(
        entity: Doctor, model: DoctorModel
    ) -> list[DoctorAvailabilityModel]:
        return [
            DoctorAvailabilityModel(
                doctor=model,
                weekday=w.weekday,
                start_hour=w.start_hour,
                start_minute=w.start_minute,
                end_hour=w.end_hour,
                end_minute=w.end_minute,
            )
            for w in entity.availability_windows
        ]


class PatientMapper:
    @staticmethod
    def to_entity(model: PatientModel) -> Patient:
        return Patient(
            id=model.id,
            name=model.name,
            cpf=model.cpf,
            birth_date=model.birth_date,
            phone=model.phone,
        )

    @staticmethod
    def to_model(entity: Patient) -> PatientModel:
        return PatientModel(
            id=entity.id,
            name=entity.name,
            cpf=entity.cpf,
            birth_date=entity.birth_date,
            phone=entity.phone,
        )


class AppointmentMapper:
    @staticmethod
    def to_entity(model: AppointmentModel) -> Appointment:
        return Appointment(
            id=model.id,
            doctor_id=model.doctor_id,
            patient_id=model.patient_id,
            time_slot=TimeSlot(start=model.start_time, end=model.end_time),
            status=AppointmentStatus(model.status),
            cancellation_reason=model.cancellation_reason,
        )

    @staticmethod
    def to_model(entity: Appointment) -> AppointmentModel:
        return AppointmentModel(
            id=entity.id,
            doctor_id=entity.doctor_id,
            patient_id=entity.patient_id,
            start_time=entity.time_slot.start,
            end_time=entity.time_slot.end,
            status=entity.status.value,
            cancellation_reason=entity.cancellation_reason,
        )
