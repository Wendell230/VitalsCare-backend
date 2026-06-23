"""
Porta de saída (output port) do domínio — define O QUE o repositório deve fazer,
sem dizer COMO (isso fica na infraestrutura).

Isso é o padrão Ports & Adapters: o domínio declara a interface,
a infraestrutura entrega a implementação.
"""

import uuid
from abc import ABC, abstractmethod

from modules.users.domain.entidades import Usuario


class RepositorioUsuario(ABC):

    @abstractmethod
    def salvar(self, usuario: Usuario, senha: str) -> Usuario:
        """Persiste um novo usuário com a senha hasheada."""

    @abstractmethod
    def buscar_por_id(self, id: uuid.UUID) -> Usuario:
        """Retorna o usuário ou lança EntityNotFoundException."""

    @abstractmethod
    def buscar_por_email(self, email: str) -> Usuario | None:
        """Retorna o usuário ou None se não encontrado."""

    @abstractmethod
    def existe_por_email(self, email: str) -> bool:
        """Verifica existência sem buscar o objeto inteiro — mais eficiente."""

    @abstractmethod
    def autenticar(self, email: str, senha: str) -> Usuario | None:
        """Valida credenciais. Retorna o usuário ou None."""
