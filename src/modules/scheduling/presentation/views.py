"""
DRF views — thin HTTP adapters.
No business rules here. Only: parse request → call use case → serialize response.
Pattern: Strategy (notification_service stub injected, swappable per channel).
"""

from __future__ import annotations

import uuid
from datetime import date

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from modules.scheduling.application.dtos import (
    CancelAppointmentCommand,
    ListDoctorAgendaQuery,
    ScheduleAppointmentCommand,
)
from modules.scheduling.application.use_cases.cancel_appointment import (
    CancelAppointmentUseCase,
)
from modules.scheduling.application.use_cases.list_doctor_agenda import (
    ListDoctorAgendaUseCase,
)
from modules.scheduling.application.use_cases.schedule_appointment import (
    ScheduleAppointmentUseCase,
)
from modules.scheduling.infrastructure.repositories import (
    DjangoAppointmentRepository,
    DjangoDoctorRepository,
    DjangoPatientRepository,
)
from modules.scheduling.presentation.serializers import (
    AppointmentResponseSerializer,
    CancelAppointmentRequestSerializer,
    ScheduleAppointmentRequestSerializer,
)


def _build_schedule_use_case() -> ScheduleAppointmentUseCase:
    """
    Manual DI wiring. In a larger app, replace with a DI container (e.g. injector).
    Pattern: Dependency Injection via factory function.
    """
    return ScheduleAppointmentUseCase(
        appointment_repo=DjangoAppointmentRepository(),
        doctor_repo=DjangoDoctorRepository(),
        patient_repo=DjangoPatientRepository(),
    )


def _build_cancel_use_case() -> CancelAppointmentUseCase:
    return CancelAppointmentUseCase(appointment_repo=DjangoAppointmentRepository())


def _build_agenda_use_case() -> ListDoctorAgendaUseCase:
    return ListDoctorAgendaUseCase(
        appointment_repo=DjangoAppointmentRepository(),
        doctor_repo=DjangoDoctorRepository(),
    )


class AppointmentListCreateView(APIView):
    def post(self, request: Request) -> Response:
        serializer = ScheduleAppointmentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        command = ScheduleAppointmentCommand(
            doctor_id=data["doctor_id"],
            patient_id=data["patient_id"],
            start_time=data["start_time"],
            end_time=data["end_time"],
        )
        dto = _build_schedule_use_case().execute(command)
        return Response(
            AppointmentResponseSerializer(dto).data,
            status=status.HTTP_201_CREATED,
        )


class AppointmentCancelView(APIView):
    def post(self, request: Request, appointment_id: uuid.UUID) -> Response:
        serializer = CancelAppointmentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        command = CancelAppointmentCommand(
            appointment_id=appointment_id,
            reason=serializer.validated_data.get("reason", ""),
        )
        dto = _build_cancel_use_case().execute(command)
        return Response(AppointmentResponseSerializer(dto).data)


class DoctorAgendaView(APIView):
    def get(self, request: Request, doctor_id: uuid.UUID) -> Response:
        date_param = request.query_params.get("date")
        if not date_param:
            return Response(
                {"detail": "Query param 'date' (YYYY-MM-DD) is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            agenda_date = date.fromisoformat(date_param)
        except ValueError:
            return Response(
                {"detail": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        query = ListDoctorAgendaQuery(doctor_id=doctor_id, date=agenda_date)
        dtos = _build_agenda_use_case().execute(query)
        return Response(AppointmentResponseSerializer(dtos, many=True).data)
