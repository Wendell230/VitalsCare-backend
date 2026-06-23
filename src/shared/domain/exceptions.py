class DomainException(Exception):
    """Root for all domain rule violations. Never subclass built-in ValueError directly."""

    default_message: str = "A domain rule was violated."

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.default_message)


class EntityNotFoundException(DomainException):
    default_message = "Entity not found."


class ValidationException(DomainException):
    default_message = "Validation failed."
