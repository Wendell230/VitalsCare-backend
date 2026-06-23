"""
Domain events for the scheduling context.
These are facts — things that happened.  Consumers decide what to do with them.
Pattern: Observer (domain side emits, infrastructure side delivers).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from shared.domain.events import DomainEvent


@dataclass(frozen=True)
class AppointmentScheduled(DomainEvent):
    appointment_id: uuid.UUID = uuid.UUID(int=0)
    doctor_id: uuid.UUID = uuid.UUID(int=0)
    patient_id: uuid.UUID = uuid.UUID(int=0)
    start_time: str = ""
    end_time: str = ""


@dataclass(frozen=True)
class AppointmentCancelled(DomainEvent):
    appointment_id: uuid.UUID = uuid.UUID(int=0)
    doctor_id: uuid.UUID = uuid.UUID(int=0)
    patient_id: uuid.UUID = uuid.UUID(int=0)
    reason: str = ""
