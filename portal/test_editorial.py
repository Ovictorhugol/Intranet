from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import Client, TestCase
from django.utils import timezone

from .models import Aviso, ConviteLocal, Selecao


class EditorTests(TestCase):
    fixtures = ["demonstracao"]

    def codigo(self):
        saida = StringIO()
        call_command("codigo_editor", stdout=saida)
        return saida.getvalue().strip()

    def login(self):
        resposta = self.client.post("/editor/entrar/", {"codigo": self.codigo()})
        self.assertRedirects(resposta, "/editor/")

    def test_sem_sessao(self):
        self.assertRedirects(self.client.get("/editor/"), "/editor/entrar/")
        self.assertEqual(self.client.post("/editor/", {"versao": 0, "pos0": 1}).status_code, 403)
        self.assertFalse(Selecao.objects.exists())

    def test_uso_unico_e_expiracao(self):
        anterior, codigo = self.codigo(), self.codigo()
        self.assertEqual(self.client.post("/editor/entrar/", {"codigo": anterior}).status_code, 403)
        ConviteLocal.objects.update(validade=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.post("/editor/entrar/", {"codigo": codigo}).status_code, 403)
        novo = self.codigo()
        self.assertEqual(self.client.post("/editor/entrar/", {"codigo": novo}).status_code, 302)
        self.assertEqual(Client().post("/editor/entrar/", {"codigo": novo}).status_code, 403)

    def test_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        self.assertEqual(cliente.post("/editor/entrar/", {"codigo": self.codigo()}).status_code, 403)
        self.login()
        cliente.cookies = self.client.cookies
        for url in ["/editor/", "/editor/sair/"]:
            self.assertEqual(cliente.post(url, {"versao": 0}).status_code, 403)

    def test_saida_e_prazo(self):
        self.login()
        self.assertLessEqual(self.client.session.get_expiry_age(), 900)
        self.assertRedirects(self.client.post("/editor/sair/"), "/")
        self.assertEqual(self.client.post("/editor/", {"versao": 0}).status_code, 403)

    def test_ordem_retorno_auto_e_conflito(self):
        self.login()
        self.assertRedirects(self.client.post("/editor/", {"versao": 0, "pos0": 1, "pos1": 3}), "/editor/")
        self.assertEqual(self.client.post("/editor/", {"versao": 0}).status_code, 409)
        self.assertEqual([a.pk for a in Client().get("/").context["destaques"]], [1, 3])
        self.assertEqual(Selecao.objects.count(), 1)
        self.client.post("/editor/", {"versao": Selecao.atual().pk})
        self.assertEqual([a.pk for a in Client().get("/").context["destaques"]], [4, 3, 2])

    def test_rejeita_inconsistencias(self):
        self.login()
        Aviso.objects.filter(pk=2).update(geral=False)
        for dados in [{"pos0":2}, {"pos0":1,"pos1":1}, {"pos1":1}, {"pos0":9999}]:
            self.assertEqual(self.client.post("/editor/", {"versao": 0, **dados}).status_code, 400)
        self.assertFalse(Selecao.objects.exists())

    def test_revalidacao(self):
        self.login()
        self.client.post("/editor/", {"versao":0, "pos0":1, "pos1":2})
        Aviso.objects.filter(pk=1).update(geral=False)
        self.assertEqual([a.pk for a in self.client.get("/").context["destaques"]], [2])
        Aviso.objects.filter(pk=2).update(fim=timezone.now())
        self.assertEqual([a.pk for a in self.client.get("/").context["destaques"]], [4, 3])
