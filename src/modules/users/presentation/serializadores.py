"""
Serializadores DRF — validam a entrada HTTP e formatam a saída JSON.

Por que não usar ModelSerializer?
Porque não queremos expor o UsuarioModel diretamente.
Aqui tudo é explícito: campo a campo, sem magia automática.
"""

from rest_framework import serializers


class SerializadorCriarUsuario(serializers.Serializer):
    """Valida o body do POST /auth/cadastro/"""

    email = serializers.EmailField()
    nome_completo = serializers.CharField(max_length=255, min_length=3)
    senha = serializers.CharField(write_only=True, min_length=8, max_length=128)


class SerializadorLogin(serializers.Serializer):
    """Valida o body do POST /auth/login/"""

    email = serializers.EmailField()
    senha = serializers.CharField(write_only=True)


class SerializadorUsuario(serializers.Serializer):
    """Formata a saída de dados do usuário (sem senha)."""

    id = serializers.UUIDField()
    email = serializers.EmailField()
    nome_completo = serializers.CharField()
    ativo = serializers.BooleanField()


class SerializadorTokenResposta(serializers.Serializer):
    """Formata a resposta completa do login com tokens + dados do usuário."""

    acesso = serializers.CharField()
    refresh = serializers.CharField()
    usuario = SerializadorUsuario()
