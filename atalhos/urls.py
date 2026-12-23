from django.urls import path, include
from . import views

urlpatterns = [
    path("links/", views.catalogo, name="links"),
    path("links/icones/<slug:nome>.png", views.icone),
    path("links/catalogo.css", views.estilo),
    path("links/catalogo.js", views.script),
    path("ti/entrar/", views.entrar, name="ti_entrar"),
    path("ti/links/", views.painel, name="ti_links"),
    path("", include("portal.urls")),
]
