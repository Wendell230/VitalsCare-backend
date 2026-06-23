"""
Caso de uso: Registrar novo usuário.

Fluxo:
1. Verifica se o e-mail já está em uso
2. Pede ao domínio para criar a entidade (com validações)
3. Pede ao repositório para persistir
4. Retorna DTO com os dados do usuário criado
"""

from modules.users.application.dtos import ComandoCriarUsuario, UsuarioDTO
from modules.users.domain.entidades import Usuario
from modules.users.domain.excecoes import EmailJaCadastradoException
from modules.users.domain.repositorios import RepositorioUsuario


class RegistrarUsuarioCasoDeUso:
    def __init__(self, repositorio: RepositorioUsuario) -> None:
        # Injeção de dependência: o caso de uso não sabe QUAL repositório,
        # só sabe que recebe um. Isso facilita testar com um repositório falso (mock).
        self._repositorio = repositorio

    def executar(self, comando: ComandoCriarUsuario) -> UsuarioDTO:
        if self._repositorio.existe_por_email(comando.email):
            raise EmailJaCadastradoException(
                f"O e-mail '{comando.email}' já está cadastrado."
            )

        # Usuario.criar() valida os dados e levanta ValidationException se inválido
        usuario = Usuario.criar(email=comando.email, nome_completo=comando.nome_completo)

        # O repositório cuida do hash da senha — o domínio nunca vê texto puro guardado
        usuario_salvo = self._repositorio.salvar(usuario, senha=comando.senha)

        return UsuarioDTO(
            id=usuario_salvo.id,
            email=usuario_salvo.email,
            nome_completo=usuario_salvo.nome_completo,
            ativo=usuario_salvo.ativo,
        )
