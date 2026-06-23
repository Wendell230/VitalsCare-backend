from django.urls import include, path

urlpatterns = [
    path(
        "api/v1/auth/",
        include("modules.users.presentation.urls", namespace="users"),
    ),
    path(
        "api/v1/scheduling/",
        include("modules.scheduling.presentation.urls", namespace="scheduling"),
    ),
]
