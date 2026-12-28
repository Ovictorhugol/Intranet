"""Ambiente exclusivo de desenvolvimento local."""
import os
from pathlib import Path
from secrets import token_urlsafe

from .base import *

ROOT = Path(__file__).resolve().parent
DATA = (Path(os.getenv("LOCALAPPDATA") or Path.home()) / "IntranetNova").resolve()
if DATA.is_relative_to(ROOT.parent):
    raise RuntimeError("Configure um diretório de dados externo ao projeto.")
DATA.mkdir(mode=0o700, exist_ok=True)
SECRET_KEY = token_urlsafe(64)
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": DATA / "demo.sqlite3",
                         "OPTIONS": {"transaction_mode": "IMMEDIATE"}}}
