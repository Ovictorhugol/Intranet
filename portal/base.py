"""Configuração comum às prévias sem acesso ao RDS."""
DEBUG = False
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
INSTALLED_APPS = ["django.contrib.sessions", "portal"]
MIDDLEWARE = [
    "portal.views.local_only",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
]
ROOT_URLCONF = "portal.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_TZ = True
SESSION_COOKIE_NAME = "intranova_local"
CSRF_COOKIE_NAME = "intranova_csrf"
SESSION_COOKIE_AGE = 900
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_SAMESITE = "Strict"
DATA_UPLOAD_MAX_MEMORY_SIZE = 16384
DATA_UPLOAD_MAX_NUMBER_FIELDS = 12
DATA_UPLOAD_MAX_NUMBER_FILES = 0


STORAGES = {
    "default": {"BACKEND": "portal.armazenamento.AnexosBloqueados"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"seguro": {"()": "portal.registros.FormatoSeguro"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "seguro"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        nome: {"handlers": ["console"], "level": "WARNING", "propagate": False}
        for nome in ("django", "django.server", "portal", "atalhos")
    },
}
