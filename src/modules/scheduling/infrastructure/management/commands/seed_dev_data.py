"""
Popula o banco com dados mínimos para testar os endpoints no Insomnia/Postman.
UUIDs fixos para que os IDs sejam sempre os mesmos entre runs.
Uso: python src/manage.py seed_dev_data
"""

import uuid
from datetime import date

from django.core.management.base import BaseCommand

from modules.scheduling.domain.entities import Doctor, Patient
from modules.scheduling.domain.value_objects import AvailabilityWindow
from modules.scheduling.infrastructure.repositories import (
    DjangoDoctorRepository,
    DjangoPatientRepository,
)

DOCTOR_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
PATIENT_ID = uuid.UUID("00000000-0000-0000-0000-000000000002")


class Command(BaseCommand):
    help = "Seed dev data: cria (ou atualiza) 1 médico e 1 paciente com IDs fixos"

    def handle(self, *args, **options) -> None:
        from modules.scheduling.infrastructure.models import (
            AppointmentModel,
            DoctorModel,
            PatientModel,
        )

        # Limpa dados anteriores para garantir idempotência
        AppointmentModel.objects.all().delete()
        DoctorModel.objects.filter(crm="CRM-SP-12345").delete()
        PatientModel.objects.filter(cpf="12345678901").delete()

        doctor_repo = DjangoDoctorRepository()
        patient_repo = DjangoPatientRepository()

        doctor = Doctor.create(
            id=DOCTOR_ID,
            name="Dr. Ana Cardoso",
            crm="CRM-SP-12345",
            specialty="Cardiologia",
            availability_windows=[
                AvailabilityWindow(weekday=0, start_hour=8, start_minute=0, end_hour=18, end_minute=0),
                AvailabilityWindow(weekday=1, start_hour=8, start_minute=0, end_hour=18, end_minute=0),
                AvailabilityWindow(weekday=2, start_hour=8, start_minute=0, end_hour=18, end_minute=0),
                AvailabilityWindow(weekday=3, start_hour=8, start_minute=0, end_hour=18, end_minute=0),
                AvailabilityWindow(weekday=4, start_hour=8, start_minute=0, end_hour=18, end_minute=0),
            ],
        )
        doctor_repo.save(doctor)

        patient = Patient.create(
            id=PATIENT_ID,
            name="João da Silva",
            cpf="12345678901",
            birth_date=date(1990, 5, 15),
            phone="11999999999",
        )
        patient_repo.save(patient)

        self.stdout.write(self.style.SUCCESS("\n✅ Dados criados/atualizados com sucesso!\n"))
        self.stdout.write("Cole esses valores no Insomnia (sempre os mesmos):\n")
        self.stdout.write(f'  doctor_id  : "{DOCTOR_ID}"')
        self.stdout.write(f'  patient_id : "{PATIENT_ID}"')
        self.stdout.write(f'\n  Médico     : {doctor.name} ({doctor.specialty})')
        self.stdout.write(f'  Paciente   : {patient.name}')
        self.stdout.write(
            "\n  Disponibilidade: Segunda a Sexta, 08:00–18:00 UTC\n"
        )
