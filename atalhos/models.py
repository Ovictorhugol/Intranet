from django.db import models
from portal.views import chave


class Link(models.Model):
    nome = models.CharField(max_length=90)
    categoria = models.CharField(max_length=65)
    descricao = models.CharField(max_length=200)
    endereco = models.URLField(max_length=1000)
    icone = models.CharField(max_length=40, blank=True)
    rapido = models.BooleanField(default=False)
    publico = models.CharField(max_length=10, choices=[("geral", "Todos na intranet"), ("ti", "Somente TI")], default="geral")
    versao = models.PositiveIntegerField(default=1)
    publicado = models.JSONField(null=True, blank=True)
    pendente = models.BooleanField(default=True)
    arquivado = models.BooleanField(default=False)

    def publicar(self):
        self.publicado = {campo: getattr(self, campo) for campo in
                          ("nome", "categoria", "descricao", "endereco", "icone", "rapido", "publico")}
        self.pendente = self.arquivado = False

    @property
    def status(self):
        if self.arquivado:
            return "Arquivado"
        if self.pendente:
            return "Alterado" if self.publicado else "Rascunho"
        return "Publicado"

    @classmethod
    def visiveis(cls, ti=False):
        itens = cls.objects.filter(arquivado=False, publicado__isnull=False)
        permitidos = ("geral", "ti") if ti else ("geral",)
        return sorted([item for item in itens.values_list("publicado", flat=True)
                       if item.get("publico") in permitidos], key=lambda item: chave(item["nome"]))


class Registro(models.Model):
    link = models.ForeignKey(Link, on_delete=models.PROTECT)
    versao = models.PositiveIntegerField()
    nome = models.CharField(max_length=90)
    acao = models.CharField(max_length=32)
    data = models.DateTimeField(auto_now_add=True)
    autor = models.CharField(max_length=48, default="TI local")
