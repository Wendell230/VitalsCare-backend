"""
Caso de uso: Obter dados do usuário autenticado.

Usado no endpoint GET /auth/perfil/ após validação do JWT.
O JWT já foi verificado pelo middleware do DRF — a view só passa o id.
"""

import uuid

from modules.users.application.dtos import UsuarioDTO
from modules.users.domain.repositorios import RepositorioUsuario


class ObterUsuarioAtualCasoDeUso:
    def __init__(self, repositorio: RepositorioUsuario) -> None:
        self._repositorio = repositorio

    def executar(self, usuario_id: uuid.UUID) -> UsuarioDTO:
        usuario = self._repositorio.buscar_por_id(usuario_id)

        return UsuarioDTO(
            id=usuario.id,
            email=usuario.email,
            nome_completo=usuario.nome_completo,
            ativo=usuario.ativo,
        )
