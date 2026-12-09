from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.urls import path

from peliculas import views
from peliculas.auth_views import SessionLoginView

urlpatterns = [
    path("", lambda request: redirect("buscar")),
    path("admin/", admin.site.urls),
    path("catalogo/", views.buscar, name="buscar"),
    path("accounts/login/", SessionLoginView.as_view(), name="login"),
    path(
        "accounts/logout/",
        auth_views.LogoutView.as_view(next_page="login"),
        name="logout",
    ),
    path("perfil/", views.perfil, name="perfil"),
]
