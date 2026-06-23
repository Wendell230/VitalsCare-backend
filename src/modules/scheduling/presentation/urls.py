from django.urls import path

from modules.scheduling.presentation.views import (
    AppointmentCancelView,
    AppointmentListCreateView,
    DoctorAgendaView,
)

app_name = "scheduling"

urlpatterns = [
    # POST /api/v1/scheduling/appointments/
    path("appointments/", AppointmentListCreateView.as_view(), name="appointment-list-create"),
    # POST /api/v1/scheduling/appointments/{id}/cancel/
    path(
        "appointments/<uuid:appointment_id>/cancel/",
        AppointmentCancelView.as_view(),
        name="appointment-cancel",
    ),
    # GET /api/v1/scheduling/doctors/{id}/agenda/?date=YYYY-MM-DD
    path(
        "doctors/<uuid:doctor_id>/agenda/",
        DoctorAgendaView.as_view(),
        name="doctor-agenda",
    ),
]
