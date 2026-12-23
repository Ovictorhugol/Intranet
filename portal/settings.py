"""Ambiente exclusivo de desenvolvimento local."""
import os
from pathlib import Path
from secrets import token_urlsafe

ROOT = Path(__file__).resolve().parent
DATA = (Path(os.getenv("LOCALAPPDATA") or Path.home()) / "IntranetNova").resolve()
if DATA.is_relative_to(ROOT.parent):
    raise RuntimeError("Configure um diretório de dados externo ao projeto.")
DATA.mkdir(mode=0o700, exist_ok=True)
SECRET_KEY = token_urlsafe(64)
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
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": DATA / "demo.sqlite3",
                         "OPTIONS": {"transaction_mode": "IMMEDIATE"}}}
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
