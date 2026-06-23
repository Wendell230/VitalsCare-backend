"""
Views da camada de apresentação — só orquestram HTTP.

Responsabilidade única de cada view:
1. Validar a requisição (via serializer)
2. Montar o comando/DTO
3. Chamar o caso de uso
4. Devolver a resposta HTTP

A geração do token JWT fica aqui propositalmente:
é detalhe de transporte HTTP, não regra de negócio do domínio.
"""

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from modules.users.application.dtos import ComandoAutenticar, ComandoCriarUsuario
from modules.users.application.use_cases.autenticar_usuario import (
    AutenticarUsuarioCasoDeUso,
)
from modules.users.application.use_cases.obter_usuario_atual import (
    ObterUsuarioAtualCasoDeUso,
)
from modules.users.application.use_cases.registrar_usuario import (
    RegistrarUsuarioCasoDeUso,
)
from modules.users.infrastructure.models import UsuarioModel
from modules.users.infrastructure.repositorios import DjangoRepositorioUsuario
from modules.users.presentation.serializadores import (
    SerializadorCriarUsuario,
    SerializadorLogin,
    SerializadorTokenResposta,
    SerializadorUsuario,
)


class CadastrarUsuarioView(APIView):
    """
    POST /api/v1/auth/cadastro/
    Cria uma nova conta. Não exige autenticação (AllowAny).
    """

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializador = SerializadorCriarUsuario(data=request.data)
        serializador.is_valid(raise_exception=True)
        dados = serializador.validated_data

        caso_de_uso = RegistrarUsuarioCasoDeUso(DjangoRepositorioUsuario())
        usuario_dto = caso_de_uso.executar(
            ComandoCriarUsuario(
                email=dados["email"],
                nome_completo=dados["nome_completo"],
                senha=dados["senha"],
            )
        )

        return Response(
            SerializadorUsuario(usuario_dto).data,
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """
    POST /api/v1/auth/login/
    Autentica e retorna par de tokens JWT + dados do usuário.
    """

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializador = SerializadorLogin(data=request.data)
        serializador.is_valid(raise_exception=True)
        dados = serializador.validated_data

        caso_de_uso = AutenticarUsuarioCasoDeUso(DjangoRepositorioUsuario())
        usuario_dto = caso_de_uso.executar(
            ComandoAutenticar(email=dados["email"], senha=dados["senha"])
        )

        # Geração do JWT: precisa do model Django (não da entidade de domínio)
        # porque simplejwt embute o user.id no payload do token.
        django_user = UsuarioModel.objects.get(id=usuario_dto.id)
        refresh = RefreshToken.for_user(django_user)

        resposta = {
            "acesso": str(refresh.access_token),
            "refresh": str(refresh),
            "usuario": usuario_dto,
        }

        return Response(
            SerializadorTokenResposta(resposta).data,
            status=status.HTTP_200_OK,
        )


class PerfilView(APIView):
    """
    GET /api/v1/auth/perfil/
    Retorna os dados do usuário autenticado.
    Requer header: Authorization: Bearer <token_de_acesso>
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        caso_de_uso = ObterUsuarioAtualCasoDeUso(DjangoRepositorioUsuario())
        usuario_dto = caso_de_uso.executar(request.user.id)

        return Response(SerializadorUsuario(usuario_dto).data)
