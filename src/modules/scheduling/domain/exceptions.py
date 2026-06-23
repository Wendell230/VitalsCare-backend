from shared.domain.exceptions import DomainException, EntityNotFoundException


class AppointmentConflictError(DomainException):
    default_message = "The requested time slot conflicts with an existing appointment."


class DoctorNotAvailableError(DomainException):
    default_message = "The doctor is not available for the requested time slot."


class AppointmentNotFoundError(EntityNotFoundException):
    default_message = "Appointment not found."


class DoctorNotFoundError(EntityNotFoundException):
    default_message = "Doctor not found."


class PatientNotFoundError(EntityNotFoundException):
    default_message = "Patient not found."
