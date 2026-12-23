from django.urls import path
from . import views, editorial

urlpatterns = [
    path("editor/", editorial.painel, name="editor"),
    path("editor/entrar/", editorial.entrar, name="entrar"),
    path("editor/sair/", editorial.sair, name="sair"),
    path("", views.mural, name="mural"),
    path("avisos/<int:pk>/", views.detalhe, name="aviso"),
    path("api/avisos/", views.mural, {"api": True}),
    path("carrossel.js", views.carrossel),
    path("portal.css", views.estilo),
]
