"""Ensaios descartáveis. Executar com o Python do ambiente Django."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "infraestrutura" / "entrega.py"


class Entrega(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items()
                    if k.upper() in {"PATH", "SYSTEMROOT", "TEMP", "TMP", "WINDIR", "COMSPEC"}}
        self.env.update(LOCALAPPDATA=str(self.base), HOME=str(self.base),
                        PYTHONUTF8="1", GIT_CONFIG_NOSYSTEM="1")

    def comando(self, *cmd, cwd=ROOT, ok=True):
        p = subprocess.run(cmd, cwd=cwd, env=self.env, capture_output=True, timeout=90)
        self.assertEqual(p.returncode == 0, ok, "Resultado inesperado no ensaio isolado")
        return p.stdout + p.stderr

    def test_indice(self):
        repo = self.base / "repo"
        repo.mkdir()
        pacote = self.base / "previa.zip"
        self.comando("git", "init", cwd=repo)
        codigo = repo / "manage.py"
        marcador = os.urandom(20).hex()
        codigo.write_text("password" + " = '" + marcador + "'")
        self.comando("git", "add", ".", cwd=repo)
        codigo.write_text("print(1)")
        logs = self.comando(sys.executable, CHECK, pacote, cwd=repo, ok=False)
        self.assertNotIn(marcador.encode(), logs)
        self.assertFalse(pacote.exists())
        (repo / ".env.local").write_text(marcador)
        self.comando("git", "add", "-f", ".", cwd=repo)
        self.comando(sys.executable, CHECK, cwd=repo, ok=False)
        self.comando("git", "rm", "--cached", ".env.local", cwd=repo)
        codigo.write_text(marcador)
        logs = self.comando(sys.executable, CHECK, pacote, cwd=repo)
        self.assertNotIn(marcador.encode(), logs)
        with ZipFile(pacote) as zipfile:
            self.assertEqual(zipfile.namelist(), ["manage.py"])
            self.assertEqual(zipfile.read("manage.py"), b"print(1)")

    def test_arquivos_sigilosos_forcados(self):
        self.comando("git", "init", cwd=self.base)
        marcador = os.urandom(24).hex()
        for nome in ("django-key", "credential.secret", "app.cred", "pgpass.conf", "id_ed25519"):
            with self.subTest(nome=nome):
                (self.base / nome).write_text(marcador)
                self.comando("git", "add", "-f", nome, cwd=self.base)
                logs = self.comando(sys.executable, CHECK, cwd=self.base, ok=False)
                self.assertNotIn(marcador.encode(), logs)
                self.comando("git", "rm", "--cached", nome, cwd=self.base)

    def test_codigos_nao_redirecionados(self):
        for entrada, cmd in (("manage.py", "codigo_editor"), ("previa.py", "codigo_ti")):
            logs = self.comando(sys.executable, entrada, cmd, ok=False)
            self.assertIn(b"terminal interativo", logs)
            self.assertEqual(len(logs.splitlines()), 1)

    def test_logs_sem_dados_do_pedido(self):
        marcador = os.urandom(24).hex()
        self.env["MARCADOR_TESTE"] = marcador
        logs = self.comando(sys.executable, "previa.py", "shell", "-c", """
import logging, os
from django.test import Client
m = os.environ["MARCADOR_TESTE"]
assert Client(HTTP_HOST="localhost").get("/inexistente/" + m + "?q=" + m).status_code == 404
try:
    raise ValueError(m)
except ValueError:
    for nome in ("portal", "atalhos", "django.server", "django.security.csrf"):
        logging.getLogger(nome).exception("dado %s", m, extra={"status_code": 403})
""")
        self.assertNotIn(marcador.encode(), logs)
        self.assertIn(b"http=404", logs)
        self.assertEqual(logs.count(b"http=403"), 4)

    def test_reinicio(self):
        self.comando(sys.executable, "manage.py", "migrate", "--noinput")
        self.comando(sys.executable, "manage.py", "loaddata", "demonstracao")
        db = self.base / "IntranetNova" / "demo.sqlite3"
        self.assertTrue(db.is_file())
        self.comando(sys.executable, "manage.py", "shell", "-c", """
from portal.models import Aviso
from django.test import Client
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
assert Aviso.objects.exists()
client = Client(HTTP_HOST='localhost')
assert client.get('/').status_code == 200
assert client.get('/media/teste.pdf').status_code == 404
assert client.get('/demo.sqlite3').status_code == 404
try:
    default_storage.save('teste.pdf', ContentFile(b'teste'))
except PermissionError:
    pass
else:
    raise AssertionError()
""")


if __name__ == "__main__":
    unittest.main()
