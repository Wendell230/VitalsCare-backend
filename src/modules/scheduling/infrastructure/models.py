"""
Django ORM models — infrastructure layer only, never imported by domain or application.
"""

from django.db import models


class DoctorModel(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=255)
    crm = models.CharField(max_length=50, unique=True)
    specialty = models.CharField(max_length=100)

    class Meta:
        app_label = "scheduling"
        db_table = "medicos"


class DoctorAvailabilityModel(models.Model):
    doctor = models.ForeignKey(
        DoctorModel,
        on_delete=models.CASCADE,
        related_name="availability_windows",
    )
    weekday = models.SmallIntegerField()
    start_hour = models.SmallIntegerField()
    start_minute = models.SmallIntegerField()
    end_hour = models.SmallIntegerField()
    end_minute = models.SmallIntegerField()

    class Meta:
        app_label = "scheduling"
        db_table = "disponibilidade_medico"


class PatientModel(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=255)
    cpf = models.CharField(max_length=14, unique=True)
    birth_date = models.DateField()
    phone = models.CharField(max_length=20)

    class Meta:
        app_label = "scheduling"
        db_table = "pacientes"


class AppointmentModel(models.Model):
    STATUS_CHOICES = [
        ("SCHEDULED", "Scheduled"),
        ("CANCELLED", "Cancelled"),
        ("COMPLETED", "Completed"),
    ]

    id = models.UUIDField(primary_key=True)
    doctor = models.ForeignKey(
        DoctorModel, on_delete=models.PROTECT, related_name="appointments"
    )
    patient = models.ForeignKey(
        PatientModel, on_delete=models.PROTECT, related_name="appointments"
    )
    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="SCHEDULED")
    cancellation_reason = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "scheduling"
        db_table = "agendamentos"
        indexes = [
            models.Index(fields=["doctor", "start_time"], name="idx_agendamento_medico_inicio"),
        ]
