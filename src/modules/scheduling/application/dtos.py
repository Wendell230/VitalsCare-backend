"""
Data Transfer Objects (DTOs) — pure dataclasses that cross layer boundaries.
Commands (write intent) and Queries (read intent) are kept separate.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date, datetime


# ── Commands (write operations) ──────────────────────────────────────────────

@dataclass(frozen=True)
class ScheduleAppointmentCommand:
    doctor_id: uuid.UUID
    patient_id: uuid.UUID
    start_time: datetime
    end_time: datetime


@dataclass(frozen=True)
class CancelAppointmentCommand:
    appointment_id: uuid.UUID
    reason: str = ""


# ── Queries (read operations) ────────────────────────────────────────────────

@dataclass(frozen=True)
class ListDoctorAgendaQuery:
    doctor_id: uuid.UUID
    date: date


# ── Response DTOs ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class AppointmentDTO:
    id: uuid.UUID
    doctor_id: uuid.UUID
    patient_id: uuid.UUID
    start_time: datetime
    end_time: datetime
    status: str
    cancellation_reason: str
