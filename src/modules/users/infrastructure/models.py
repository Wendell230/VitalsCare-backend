"""
Modelo Django para o usuário do sistema.

Por que AbstractUser e não AbstractBaseUser?
AbstractUser já entrega:  is_active, is_staff, is_superuser, date_joined,
password hashing, last_login, grupos e permissões.
AbstractBaseUser exige implementar tudo do zero — só vale a pena em casos muito específicos.

Removemos username, first_name e last_name porque usamos email como login
e nome_completo como campo único de nome.
"""

import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class GerenciadorUsuario(BaseUserManager):
    """
    Gerenciador customizado necessário porque trocamos username por email.
    Django exige que o manager saiba criar users com os campos corretos.
    """

    def create_user(
        self, email: str, nome_completo: str, password: str | None = None, **extra_fields
    ) -> "UsuarioModel":
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        email = self.normalize_email(email)
        user = self.model(email=email, nome_completo=nome_completo, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self, email: str, nome_completo: str, password: str | None = None, **extra_fields
    ) -> "UsuarioModel":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, nome_completo, password, **extra_fields)


class UsuarioModel(AbstractUser):
    # UUID como chave primária — consistente com o restante do projeto
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # email é o novo campo de login (USERNAME_FIELD abaixo)
    email = models.EmailField(unique=True)

    # Substituímos first_name + last_name por nome_completo
    nome_completo = models.CharField(max_length=255)

    # Desativamos o campo username que AbstractUser herda
    username = None  # type: ignore[assignment]
    first_name = None  # type: ignore[assignment]
    last_name = None  # type: ignore[assignment]

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome_completo"]

    objects = GerenciadorUsuario()  # type: ignore[assignment]

    class Meta:
        app_label = "users"
        db_table = "usuarios"
