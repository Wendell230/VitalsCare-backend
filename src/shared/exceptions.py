from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from modules.users.domain.excecoes import (
    CredenciaisInvalidasException,
    EmailJaCadastradoException,
)
from shared.domain.exceptions import (
    DomainException,
    EntityNotFoundException,
    ValidationException,
)


def drf_exception_handler(exc: Exception, context: dict) -> Response | None:
    """
    Mapeia exceções de domínio para respostas HTTP.
    O DRF trata automaticamente as suas próprias exceções (serializer errors, etc).
    """
    if isinstance(exc, EntityNotFoundException):
        return Response({"detalhe": str(exc)}, status=status.HTTP_404_NOT_FOUND)

    if isinstance(exc, ValidationException):
        return Response({"detalhe": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

    if isinstance(exc, EmailJaCadastradoException):
        return Response({"detalhe": str(exc)}, status=status.HTTP_409_CONFLICT)

    if isinstance(exc, CredenciaisInvalidasException):
        return Response({"detalhe": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)

    if isinstance(exc, DomainException):
        return Response({"detalhe": str(exc)}, status=status.HTTP_409_CONFLICT)

    return exception_handler(exc, context)
