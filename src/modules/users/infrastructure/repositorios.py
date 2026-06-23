"""
Implementação concreta do RepositorioUsuario usando Django ORM.

Esta classe é o "adapter" no padrão Ports & Adapters.
Ela conhece tanto o domínio quanto a infraestrutura (Django).
O domínio NUNCA a importa diretamente — recebe via injeção de dependência.
"""

import uuid

from django.contrib.auth import authenticate

from modules.users.domain.entidades import Usuario
from modules.users.domain.repositorios import RepositorioUsuario
from modules.users.infrastructure.mapeadores import MapeadorUsuario
from modules.users.infrastructure.models import UsuarioModel
from shared.domain.exceptions import EntityNotFoundException


class DjangoRepositorioUsuario(RepositorioUsuario):

    def salvar(self, usuario: Usuario, senha: str) -> Usuario:
        """
        Cria o registro no banco.
        set_password() faz o hash da senha com PBKDF2 (padrão Django).
        O texto puro NUNCA é salvo.
        """
        model = UsuarioModel(
            id=usuario.id,
            email=usuario.email,
            nome_completo=usuario.nome_completo,
        )
        model.set_password(senha)
        model.save()
        return MapeadorUsuario.para_dominio(model)

    def buscar_por_id(self, id: uuid.UUID) -> Usuario:
        try:
            model = UsuarioModel.objects.get(id=id)
            return MapeadorUsuario.para_dominio(model)
        except UsuarioModel.DoesNotExist:
            raise EntityNotFoundException(f"Usuário '{id}' não encontrado.")

    def buscar_por_email(self, email: str) -> Usuario | None:
        try:
            model = UsuarioModel.objects.get(email=email)
            return MapeadorUsuario.para_dominio(model)
        except UsuarioModel.DoesNotExist:
            return None

    def existe_por_email(self, email: str) -> bool:
        return UsuarioModel.objects.filter(email=email).exists()

    def autenticar(self, email: str, senha: str) -> Usuario | None:
        """
        Django's authenticate() verifica o hash da senha internamente.
        Como USERNAME_FIELD = 'email', passamos email= como kwarg.
        Retorna None se credenciais inválidas — nunca lança exceção aqui.
        """
        model = authenticate(email=email, password=senha)
        if model is None:
            return None
        return MapeadorUsuario.para_dominio(model)  # type: ignore[arg-type]
