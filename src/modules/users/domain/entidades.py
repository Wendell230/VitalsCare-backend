"""
Entidade de domínio Usuario — pura Python, sem dependência de Django ou banco.

Regra: esta camada nunca importa nada de fora do próprio domínio.
"""

from dataclasses import dataclass
from datetime import datetime

from shared.domain.entity import Entity
from shared.domain.exceptions import ValidationException


@dataclass(eq=False)
class Usuario(Entity):
    """
    Representa um usuário do sistema.

    Herda de Entity para ganhar:
    - id UUID gerado automaticamente
    - __eq__ e __hash__ por identidade (não por valor dos campos)
    - suporte a Domain Events (record_event / pull_events)
    """

    email: str = ""
    nome_completo: str = ""
    ativo: bool = True
    criado_em: datetime | None = None

    @classmethod
    def criar(cls, email: str, nome_completo: str) -> "Usuario":
        """
        Factory method — única forma permitida de criar um novo usuário.
        Centraliza as validações de negócio aqui, não nos serializers.
        """
        email = email.strip().lower()
        nome_completo = nome_completo.strip()

        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise ValidationException("Email inválido.")

        if not nome_completo or len(nome_completo) < 3:
            raise ValidationException("Nome completo deve ter ao menos 3 caracteres.")

        return cls(email=email, nome_completo=nome_completo)
