"""Vistas de autenticación para la práctica de sesiones."""
import secrets

from django.contrib.auth import views as auth_views


class SessionLoginView(auth_views.LoginView):
    """Crea una sesión anónima observable antes de autenticar.

    El inicio de sesión de Django llama a request.session.cycle_key() para
    cambiar el identificador y mitigar session fixation. El marcador es
    temporal y no contiene información sensible.
    """
    template_name = "registration/login.html"
    redirect_authenticated_user = True

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            request.session["marcador_prelogin"] = secrets.token_hex(4)
        return super().get(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)  # autentica y regenera la clave.
        self.request.session.pop("marcador_prelogin", None)
        return response
