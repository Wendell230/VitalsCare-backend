from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from modules.users.presentation.views import (
    CadastrarUsuarioView,
    LoginView,
    PerfilView,
)

app_name = "users"

urlpatterns = [
    path("cadastro/", CadastrarUsuarioView.as_view(), name="cadastro"),
    path("login/", LoginView.as_view(), name="login"),
    path("token/atualizar/", TokenRefreshView.as_view(), name="token-atualizar"),
    path("perfil/", PerfilView.as_view(), name="perfil"),
]
