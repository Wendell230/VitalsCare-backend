"""
API integration tests — exercises the full HTTP stack against a real database.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

import pytest
from rest_framework.test import APIClient

from modules.scheduling.domain.entities import Doctor, Patient
from modules.scheduling.domain.value_objects import AvailabilityWindow
from modules.scheduling.infrastructure.repositories import (
    DjangoDoctorRepository,
    DjangoPatientRepository,
)

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def persisted_doctor() -> Doctor:
    doctor = Doctor.create(
        name="Dr. API Test",
        crm="CRM-SP-88888",
        specialty="General",
        availability_windows=[
            AvailabilityWindow(
                weekday=0, start_hour=8, start_minute=0, end_hour=18, end_minute=0
            )
        ],
    )
    DjangoDoctorRepository().save(doctor)
    return doctor


@pytest.fixture
def persisted_patient() -> Patient:
    patient = Patient.create(
        name="API Patient",
        cpf="55566677700",
        birth_date=date(1995, 7, 10),
        phone="11966666666",
    )
    DjangoPatientRepository().save(patient)
    return patient


class TestScheduleAppointmentEndpoint:
    URL = "/api/v1/scheduling/appointments/"

    def test_creates_appointment_successfully(
        self,
        api_client: APIClient,
        persisted_doctor: Doctor,
        persisted_patient: Patient,
    ) -> None:
        payload = {
            "doctor_id": str(persisted_doctor.id),
            "patient_id": str(persisted_patient.id),
            "start_time": "2026-06-22T09:00:00Z",
            "end_time": "2026-06-22T10:00:00Z",
        }
        response = api_client.post(self.URL, payload, format="json")
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "SCHEDULED"
        assert data["doctor_id"] == str(persisted_doctor.id)

    def test_returns_409_on_conflict(
        self,
        api_client: APIClient,
        persisted_doctor: Doctor,
        persisted_patient: Patient,
    ) -> None:
        payload = {
            "doctor_id": str(persisted_doctor.id),
            "patient_id": str(persisted_patient.id),
            "start_time": "2026-06-22T11:00:00Z",
            "end_time": "2026-06-22T12:00:00Z",
        }
        api_client.post(self.URL, payload, format="json")
        response = api_client.post(self.URL, payload, format="json")
        assert response.status_code == 409

    def test_returns_404_for_unknown_doctor(
        self, api_client: APIClient, persisted_patient: Patient
    ) -> None:
        payload = {
            "doctor_id": str(uuid.uuid4()),
            "patient_id": str(persisted_patient.id),
            "start_time": "2026-06-22T09:00:00Z",
            "end_time": "2026-06-22T10:00:00Z",
        }
        response = api_client.post(self.URL, payload, format="json")
        assert response.status_code == 404

    def test_returns_400_for_invalid_time_range(
        self,
        api_client: APIClient,
        persisted_doctor: Doctor,
        persisted_patient: Patient,
    ) -> None:
        payload = {
            "doctor_id": str(persisted_doctor.id),
            "patient_id": str(persisted_patient.id),
            "start_time": "2026-06-22T10:00:00Z",
            "end_time": "2026-06-22T09:00:00Z",
        }
        response = api_client.post(self.URL, payload, format="json")
        assert response.status_code == 400

    def test_returns_409_when_outside_availability(
        self,
        api_client: APIClient,
        persisted_doctor: Doctor,
        persisted_patient: Patient,
    ) -> None:
        payload = {
            "doctor_id": str(persisted_doctor.id),
            "patient_id": str(persisted_patient.id),
            "start_time": "2026-06-22T20:00:00Z",
            "end_time": "2026-06-22T21:00:00Z",
        }
        response = api_client.post(self.URL, payload, format="json")
        assert response.status_code == 409


class TestCancelAppointmentEndpoint:
    def test_cancels_successfully(
        self,
        api_client: APIClient,
        persisted_doctor: Doctor,
        persisted_patient: Patient,
    ) -> None:
        create_payload = {
            "doctor_id": str(persisted_doctor.id),
            "patient_id": str(persisted_patient.id),
            "start_time": "2026-06-22T13:00:00Z",
            "end_time": "2026-06-22T14:00:00Z",
        }
        create_response = api_client.post(
            "/api/v1/scheduling/appointments/", create_payload, format="json"
        )
        appointment_id = create_response.json()["id"]

        cancel_url = f"/api/v1/scheduling/appointments/{appointment_id}/cancel/"
        response = api_client.post(
            cancel_url, {"reason": "Patient request"}, format="json"
        )
        assert response.status_code == 200
        assert response.json()["status"] == "CANCELLED"

    def test_returns_404_for_unknown_appointment(self, api_client: APIClient) -> None:
        url = f"/api/v1/scheduling/appointments/{uuid.uuid4()}/cancel/"
        response = api_client.post(url, {}, format="json")
        assert response.status_code == 404


class TestDoctorAgendaEndpoint:
    def test_returns_agenda_for_date(
        self,
        api_client: APIClient,
        persisted_doctor: Doctor,
        persisted_patient: Patient,
    ) -> None:
        api_client.post(
            "/api/v1/scheduling/appointments/",
            {
                "doctor_id": str(persisted_doctor.id),
                "patient_id": str(persisted_patient.id),
                "start_time": "2026-06-22T16:00:00Z",
                "end_time": "2026-06-22T17:00:00Z",
            },
            format="json",
        )

        url = f"/api/v1/scheduling/doctors/{persisted_doctor.id}/agenda/"
        response = api_client.get(url, {"date": "2026-06-22"})
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_returns_400_without_date_param(
        self, api_client: APIClient, persisted_doctor: Doctor
    ) -> None:
        url = f"/api/v1/scheduling/doctors/{persisted_doctor.id}/agenda/"
        response = api_client.get(url)
        assert response.status_code == 400

    def test_returns_404_for_unknown_doctor(self, api_client: APIClient) -> None:
        url = f"/api/v1/scheduling/doctors/{uuid.uuid4()}/agenda/"
        response = api_client.get(url, {"date": "2026-06-22"})
        assert response.status_code == 404
