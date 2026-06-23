"""
Domain entities for the scheduling context — zero Django imports.
Factory methods encapsulate construction rules (Factory pattern).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime

from shared.domain.entity import Entity
from shared.domain.exceptions import DomainException, ValidationException

from modules.scheduling.domain.events import AppointmentCancelled, AppointmentScheduled
from modules.scheduling.domain.value_objects import (
    AppointmentStatus,
    AvailabilityWindow,
    TimeSlot,
)


@dataclass(eq=False)
class Patient(Entity):
    name: str = ""
    cpf: str = ""
    birth_date: date | None = None
    phone: str = ""

    @classmethod
    def create(
        cls,
        name: str,
        cpf: str,
        birth_date: date,
        phone: str,
        id: uuid.UUID | None = None,
    ) -> "Patient":
        if not name.strip():
            raise ValidationException("Patient name cannot be empty.")
        if len(cpf.replace(".", "").replace("-", "")) != 11:
            raise ValidationException("CPF must have 11 digits.")
        return cls(
            id=id or uuid.uuid4(),
            name=name.strip(),
            cpf=cpf,
            birth_date=birth_date,
            phone=phone,
        )


@dataclass(eq=False)
class Doctor(Entity):
    name: str = ""
    crm: str = ""
    specialty: str = ""
    availability_windows: list[AvailabilityWindow] = field(default_factory=list)

    @classmethod
    def create(
        cls,
        name: str,
        crm: str,
        specialty: str,
        availability_windows: list[AvailabilityWindow] | None = None,
        id: uuid.UUID | None = None,
    ) -> "Doctor":
        if not name.strip():
            raise ValidationException("Doctor name cannot be empty.")
        if not crm.strip():
            raise ValidationException("CRM cannot be empty.")
        return cls(
            id=id or uuid.uuid4(),
            name=name.strip(),
            crm=crm.strip(),
            specialty=specialty.strip(),
            availability_windows=availability_windows or [],
        )

    def is_available_for(self, slot: TimeSlot) -> bool:
        """True when at least one availability window fully contains the slot."""
        return any(w.contains_slot(slot) for w in self.availability_windows)


@dataclass(eq=False)
class Appointment(Entity):
    """
    Aggregate root for the scheduling context.
    Encapsulates all state transitions and domain event emission.
    """

    doctor_id: uuid.UUID = field(default_factory=uuid.uuid4)
    patient_id: uuid.UUID = field(default_factory=uuid.uuid4)
    time_slot: TimeSlot = field(
        default_factory=lambda: TimeSlot(
            start=datetime(2000, 1, 1, 8, 0),
            end=datetime(2000, 1, 1, 9, 0),
        )
    )
    status: AppointmentStatus = AppointmentStatus.SCHEDULED
    cancellation_reason: str = ""

    # Factory pattern — single creation path with invariant enforcement
    @classmethod
    def schedule(
        cls,
        doctor_id: uuid.UUID,
        patient_id: uuid.UUID,
        time_slot: TimeSlot,
        id: uuid.UUID | None = None,
    ) -> "Appointment":
        appt = cls(
            id=id or uuid.uuid4(),
            doctor_id=doctor_id,
            patient_id=patient_id,
            time_slot=time_slot,
            status=AppointmentStatus.SCHEDULED,
        )
        # Domain event (Observer — emit on creation)
        appt.record_event(
            AppointmentScheduled(
                appointment_id=appt.id,
                doctor_id=doctor_id,
                patient_id=patient_id,
                start_time=time_slot.start.isoformat(),
                end_time=time_slot.end.isoformat(),
            )
        )
        return appt

    def cancel(self, reason: str = "") -> None:
        if self.status != AppointmentStatus.SCHEDULED:
            raise DomainException(
                f"Cannot cancel an appointment in status '{self.status.value}'."
            )
        self.status = AppointmentStatus.CANCELLED
        self.cancellation_reason = reason
        self.record_event(
            AppointmentCancelled(
                appointment_id=self.id,
                doctor_id=self.doctor_id,
                patient_id=self.patient_id,
                reason=reason,
            )
        )

    def complete(self) -> None:
        if self.status != AppointmentStatus.SCHEDULED:
            raise DomainException(
                f"Cannot complete an appointment in status '{self.status.value}'."
            )
        self.status = AppointmentStatus.COMPLETED
