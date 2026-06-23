"""
Repository interfaces (ports) — pure Python ABCs, no persistence details.
Implementations live in the infrastructure layer (Hexagonal: ports & adapters).
"""

from __future__ import annotations

import abc
import uuid
from datetime import date

from modules.scheduling.domain.entities import Appointment, Doctor, Patient


class AppointmentRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, appointment: Appointment) -> None: ...

    @abc.abstractmethod
    def find_by_id(self, appointment_id: uuid.UUID) -> Appointment | None: ...

    @abc.abstractmethod
    def find_by_doctor_and_date(
        self, doctor_id: uuid.UUID, date: date
    ) -> list[Appointment]: ...

    @abc.abstractmethod
    def find_conflicting(
        self, doctor_id: uuid.UUID, start: str, end: str
    ) -> list[Appointment]: ...


class DoctorRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, doctor: Doctor) -> None: ...

    @abc.abstractmethod
    def find_by_id(self, doctor_id: uuid.UUID) -> Doctor | None: ...


class PatientRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, patient: Patient) -> None: ...

    @abc.abstractmethod
    def find_by_id(self, patient_id: uuid.UUID) -> Patient | None: ...
