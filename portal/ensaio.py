"""Configuração exclusiva do ensaio de infraestrutura, sem serviço HTTP."""
from pathlib import Path
from .base import *
from .ambiente import ambiente_servico

ROOT = Path(__file__).resolve().parent
DATA, SECRET_KEY = ambiente_servico(ROOT.parent)
MEDIA_ROOT = DATA / "privado"
ALLOWED_HOSTS = []
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": DATA / "demo.sqlite3",
                         "OPTIONS": {"transaction_mode": "IMMEDIATE"}}}
