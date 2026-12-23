from .settings import *

INSTALLED_APPS = [*INSTALLED_APPS, "atalhos"]
DATABASES = {"default": {**DATABASES["default"], "NAME": DATA / "links-preview.sqlite3"}}
SESSION_COOKIE_NAME = "intranova_previa"
CSRF_COOKIE_NAME = "intranova_previa_csrf"
ROOT_URLCONF = "atalhos.urls"
PREVIA_LINKS = True


def contexto_previa(request):
    return {"previa": True}


TEMPLATES = [{**TEMPLATES[0], "OPTIONS": {"context_processors": ["portal.previa.contexto_previa"]}}]
