"""Configuración del proyecto Videoclub (práctica de seguridad web, solo desarrollo)."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "clave-de-practica-cambiar-si-se-publica"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_extensions",  # runserver_plus permite probar HTTPS en desarrollo.
    "peliculas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "videoclub.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        # APP_DIRS busca peliculas/templates/. El autoescape queda activo (valor por defecto).
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "videoclub.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Tijuana"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Autenticación y sesiones (práctica académica; configuración local de desarrollo).
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "perfil"
LOGOUT_REDIRECT_URL = "login"

# Backend de base de datos: los datos de sesión permanecen en Django/SQLite.
# El navegador recibe únicamente la cookie con el identificador aleatorio.
SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_AGE = 180  # 3 minutos en segundos.
SESSION_SAVE_EVERY_REQUEST = True  # renueva la expiración en cada petición autenticada.
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
SESSION_COOKIE_SECURE = True      # solo enviar la cookie por HTTPS.
SESSION_COOKIE_HTTPONLY = True    # JavaScript no puede leer document.cookie.
SESSION_COOKIE_SAMESITE = "Lax"   # defensa adicional contra solicitudes CSRF cross-site.

# También protege la cookie CSRF cuando se utiliza el formulario de acceso.
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
