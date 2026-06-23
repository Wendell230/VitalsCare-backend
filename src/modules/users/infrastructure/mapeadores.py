"""
Mapper: converte entre UsuarioModel (ORM) e Usuario (domínio).

Por que existe?
Para que o domínio nunca saiba que existe Django.
A entidade de domínio Usuario é Python puro.
O UsuarioModel é Django ORM.
O mapeador faz a ponte sem contaminar nenhum dos dois lados.
"""

from modules.users.domain.entidades import Usuario
from modules.users.infrastructure.models import UsuarioModel


class MapeadorUsuario:

    @staticmethod
    def para_dominio(model: UsuarioModel) -> Usuario:
        return Usuario(
            id=model.id,
            email=model.email,
            nome_completo=model.nome_completo,
            ativo=model.is_active,
            criado_em=model.date_joined,
        )
