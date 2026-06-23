"""
DTOs (Data Transfer Objects) da camada de aplicação.

Por que DTOs?
A entidade de domínio (Usuario) tem comportamentos e regras.
O DTO é só dados — ideal para trafegar entre camadas sem vazar lógica.
A view recebe DTO, não entidade de domínio.
"""

import uuid
from dataclasses import dataclass


@dataclass
class ComandoCriarUsuario:
    """Dados necessários para criar uma conta."""

    email: str
    nome_completo: str
    senha: str


@dataclass
class ComandoAutenticar:
    """Credenciais para login."""

    email: str
    senha: str


@dataclass
class UsuarioDTO:
    """Representação segura do usuário para trafegar entre camadas."""

    id: uuid.UUID
    email: str
    nome_completo: str
    ativo: bool
