from django.conf import settings
import unittest

if not getattr(settings, "PREVIA_LINKS", False):
    raise unittest.SkipTest("Use previa.py test para o catálogo isolado")

from io import StringIO
from django.core.management import call_command
from django.test import Client, TestCase
from .models import Link, Registro


class CatalogoTests(TestCase):
    def setUp(self):
        self.visitante = Client()
        self.dados = dict(nome="Meu portal", descricao="Ajuda",
                          endereco="https://example.org/", categoria="Ferramentas",
                          publico="geral", rapido="on", versao=0, acao="publicar")
        self.novo = "/ti/links/?editar=novo"
        saida = StringIO()
        call_command("codigo_ti", stdout=saida)
        self.codigo = saida.getvalue().strip()
        self.assertEqual(self.client.post("/ti/entrar/", {"codigo": self.codigo}).status_code, 302)

    def gravar(self, pk="novo", **mudancas):
        url = "/ti/links/?editar=" + str(pk)
        return self.client.post(url, self.dados | mudancas)

    def test_rascunho_publicacao_edicao_retirada(self):
        self.assertEqual(self.gravar(acao="salvar").status_code, 302)
        pk = Link.objects.get().pk
        self.assertNotContains(self.visitante.get("/links/"), "Meu portal")
        self.assertEqual(self.gravar(pk, versao=1).status_code, 302)
        self.assertContains(self.visitante.get("/links/"), "Meu portal")
        self.assertContains(self.visitante.get("/"), "Meu portal")
        self.gravar(pk, versao=2, nome="Outro portal", acao="salvar")
        self.assertContains(self.visitante.get("/links/"), "Meu portal")
        self.assertNotContains(self.visitante.get("/links/"), "Outro portal")
        self.gravar(pk, versao=3, nome="Outro portal")
        self.assertContains(self.visitante.get("/links/"), "Outro portal")
        self.gravar(pk, versao=4, acao="arquivar")
        self.assertNotContains(self.visitante.get("/links/"), "Outro portal")
        self.assertNotContains(self.visitante.get("/"), "Outro portal")
        self.assertEqual(Registro.objects.count(), 5)
        self.gravar(pk, versao=5)
        self.assertContains(self.visitante.get("/links/"), "Meu portal")

    def test_visibilidade(self):
        self.gravar(publico="ti", categoria="Privada")
        for rota in ["/", "/links/"]:
            self.assertNotContains(self.visitante.get(rota), "Meu portal")
            self.assertContains(self.client.get(rota), "Meu portal")
        self.assertNotContains(self.visitante.get("/links/"), "Privada")
        self.client.post("/editor/sair/")
        self.assertNotContains(self.client.get("/links/"), "Meu portal")

    def test_permissoes(self):
        self.assertEqual(self.visitante.post(self.novo, self.dados).status_code, 403)
        self.assertEqual(self.visitante.post("/ti/entrar/", {"codigo": self.codigo}).status_code, 403)
        codigo = StringIO()
        call_command("codigo_editor", stdout=codigo)
        self.visitante.post("/editor/entrar/", {"codigo": codigo.getvalue().strip()})
        self.assertEqual(self.visitante.post(self.novo, self.dados).status_code, 403)
        protegido = Client(enforce_csrf_checks=True)
        protegido.cookies = self.client.cookies
        self.assertEqual(protegido.post(self.novo, self.dados).status_code, 403)
        self.assertFalse(Link.objects.exists())

    def test_destinos_e_html(self):
        for valor in ["file:///tmp/exemplo", "javascript:void(0)", "https://usuario@example.org/",
                      "https://example.org/?token=exemplo"]:
            self.assertEqual(self.gravar(endereco=valor).status_code, 400)
        self.assertFalse(Link.objects.exists())
        self.gravar(nome="<b>Exemplo</b>")
        self.assertContains(self.visitante.get("/links/"), "&lt;b&gt;Exemplo&lt;/b&gt;")

    def test_versao_concorrente(self):
        self.gravar()
        self.assertEqual(self.gravar(Link.objects.get().pk, versao=0, nome="Outro").status_code, 409)
        self.assertEqual(Link.objects.get().nome, "Meu portal")
