"""
Caso de uso: Autenticar usuário (login).

Fluxo:
1. Delega a verificação de credenciais ao repositório
2. Se inválidas, lança CredenciaisInvalidasException
3. Retorna a entidade de domínio (a view vai gerar o token JWT)

Por que retornar a entidade e não o DTO?
A view precisa do id para gerar o token JWT com simplejwt.
O DTO tem os mesmos dados — aqui optamos por retornar o DTO já montado.
"""

from modules.users.application.dtos import ComandoAutenticar, UsuarioDTO
from modules.users.domain.excecoes import CredenciaisInvalidasException
from modules.users.domain.repositorios import RepositorioUsuario


class AutenticarUsuarioCasoDeUso:
    def __init__(self, repositorio: RepositorioUsuario) -> None:
        self._repositorio = repositorio

    def executar(self, comando: ComandoAutenticar) -> UsuarioDTO:
        usuario = self._repositorio.autenticar(
            email=comando.email, senha=comando.senha
        )

        if usuario is None:
            # Nunca dizer se foi o e-mail ou a senha que errou — segurança
            raise CredenciaisInvalidasException("E-mail ou senha inválidos.")

        return UsuarioDTO(
            id=usuario.id,
            email=usuario.email,
            nome_completo=usuario.nome_completo,
            ativo=usuario.ativo,
        )
