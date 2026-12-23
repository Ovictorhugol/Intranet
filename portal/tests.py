from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from .models import Aviso


class LeituraTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.base = dict(titulo="Comunicação", texto="Reunião geral", setor="RH",
                        categoria="evento", geral=True, publicado=True)
        cls.atual = Aviso.objects.create(**cls.base)

    def test_leitura_sem_conta(self):
        for url in ("/", f"/avisos/{self.atual.pk}/", "/api/avisos/"):
            resposta = self.client.get(url)
            self.assertEqual(resposta.status_code, 200)
            self.assertFalse(resposta.cookies)
            self.assertEqual(resposta["Cache-Control"], "no-store")
            self.assertIn("default-src 'none'", resposta["Content-Security-Policy"])

    def test_restricao_em_todas_as_rotas(self):
        agora = timezone.now()
        for campo in ({"geral":False}, {"publicado":False},
                      {"inicio":agora + timedelta(hours=1)}, {"fim":agora}):
            with self.subTest(campo=campo):
                item = Aviso.objects.create(**(self.base | campo | {"titulo":"Reservado"}))
                for url in ("/", "/?q=reservado", "/api/avisos/", "/api/avisos/?q=reservado"):
                    self.assertNotContains(self.client.get(url, HTTP_X_USER="TI"), "Reservado")
                self.assertEqual(self.client.get(f"/avisos/{item.pk}/").status_code, 404)

    def test_busca_e_categoria(self):
        for busca in ("reuniao", "COMUNICACAO", "rh"):
            self.assertEqual(len(self.client.get("/api/avisos/", {"q":busca,"tipo":"evento"}).json()["avisos"]), 1)
        self.assertContains(self.client.get("/?tipo=servico"), "Nenhum comunicado")

    def test_sem_escrita(self):
        for metodo in ("POST", "PUT", "PATCH", "DELETE"):
            for url in ("/", "/api/avisos/", "/upload/", "/admin/"):
                self.assertEqual(self.client.generic(metodo,url).status_code, 405)
        self.assertEqual(Aviso.objects.count(), 1)

    def test_rede(self):
        self.assertEqual(self.client.get("/", REMOTE_ADDR="192.0.2.1",
                                         HTTP_X_FORWARDED_FOR="127.0.0.1").status_code, 403)
        self.assertEqual(self.client.get("/", HTTP_HOST="externo.invalid").status_code, 400)

    def test_arquivos_privados(self):
        for url in ("/.env", "/media/exemplo.pdf", "/portal/settings.py", "/demo.sqlite3", "/admin/"):
            self.assertEqual(self.client.get(url).status_code, 404)

    def test_escapa_html(self):
        self.atual.texto = "<b>exemplo</b>"
        self.atual.save()
        self.assertContains(self.client.get(f"/avisos/{self.atual.pk}/"), "&lt;b&gt;exemplo&lt;/b&gt;")

    def test_carrossel(self):
        self.assertContains(self.client.get("/"), 'class="slide"', count=1)
        for i in range(4):
            Aviso.objects.create(**(self.base | {"titulo":f"Comunicado {i}"}))
        resposta = self.client.get("/")
        self.assertContains(resposta, 'class="slide"', count=3)
        destaque = resposta.content.decode().split('class="grid"')[0]
        self.assertIn("Comunicado 3", destaque)
        self.assertNotIn("Comunicado 0", destaque)
        for url in ("/?q=RH", "/?tipo=evento"):
            self.assertNotContains(self.client.get(url), 'class="hero"')
        Aviso.objects.update(geral=False)
        self.assertNotContains(self.client.get("/"), 'class="hero"')
