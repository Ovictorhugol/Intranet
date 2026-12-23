from django.db import models
from django.utils import timezone


class Aviso(models.Model):
    class Categoria(models.TextChoices):
        NOTICIA = "noticia", "Notícias"
        EVENTO = "evento", "Eventos"
        SERVICO = "servico", "Serviços"

    titulo = models.CharField(max_length=160)
    texto = models.TextField()
    setor = models.CharField(max_length=80)
    categoria = models.CharField(max_length=12, choices=Categoria.choices)
    geral = models.BooleanField(default=False)
    publicado = models.BooleanField(default=False)
    inicio = models.DateTimeField(default=timezone.now)
    fim = models.DateTimeField(null=True, blank=True)

    @classmethod
    def mural(cls):
        agora = timezone.now()
        return cls.objects.filter(
            models.Q(fim__isnull=True) | models.Q(fim__gt=agora),
            publicado=True, geral=True, inicio__lte=agora,
        ).order_by("-inicio", "-pk")


class ConviteLocal(models.Model):
    resumo = models.CharField(max_length=64)
    validade = models.DateTimeField()


class Selecao(models.Model):
    criado = models.DateTimeField(auto_now_add=True)
    editor = models.CharField(max_length=80)
    ordem = models.JSONField(default=list)

    @classmethod
    def atual(cls):
        return cls.objects.order_by("-pk").first()

    @staticmethod
    def resolver(avisos, selecao):
        por_id = {a.pk: a for a in avisos}
        ordem = selecao.ordem if selecao else []
        return [por_id[i] for i in ordem if i in por_id] or list(por_id.values())[:3]
