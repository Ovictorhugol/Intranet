import os
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

from django.core.signing import BadSignature, Signer
from .ambiente import ler_chave, verificar_permissoes


class CredencialExterna(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)
        self.projeto = self.pasta / "projeto"
        self.projeto.mkdir()
        self.arquivo = self.pasta / "django-key"

    def emitir(self):
        self.arquivo.write_bytes(token_hex(64).encode("ascii") + b"\n")
        if os.name == "posix":
            self.arquivo.chmod(0o600)
        return Signer(key=ler_chave(self.pasta, self.projeto), fallback_keys=[])

    def test_rotacao(self):
        antigo = self.emitir().sign("ensaio")
        novo = self.emitir()
        with self.assertRaises(BadSignature):
            novo.unsign(antigo)
        self.assertEqual(novo.unsign(novo.sign("novo")), "novo")

    def test_ausente_ou_invalida(self):
        with self.assertRaises(RuntimeError):
            ler_chave(self.pasta, self.projeto)
        for valor in ("", "curto", "a" * 256, "q" * 128):
            self.arquivo.write_text(valor, encoding="ascii")
            if os.name == "posix":
                self.arquivo.chmod(0o600)
            with self.assertRaisesRegex(RuntimeError, "^Credencial externa recusada [(]formato[)][.]$"):
                ler_chave(self.pasta, self.projeto)

    def test_projeto_recusado(self):
        self.emitir()
        with self.assertRaises(RuntimeError):
            ler_chave(self.pasta, self.pasta)

    def test_recusa_leitura(self):
        self.emitir()
        with mock.patch.object(Path, "open", side_effect=PermissionError):
            with self.assertRaises(RuntimeError):
                ler_chave(self.pasta, self.projeto)

    def test_recusa_link_fisico(self):
        self.emitir()
        (self.pasta / "copia").hardlink_to(self.arquivo)
        with self.assertRaises(RuntimeError):
            ler_chave(self.pasta, self.projeto)

class AcessoSystemd(TestCase):
    acl = bytes.fromhex(
        "02000000 01000400ffffffff 02000400e7030000 04000000ffffffff "
        "10000400ffffffff 20000000ffffffff"
    )

    def validar(self, dados, modo=0o440, dono=0):
        with mock.patch.object(os, "getxattr", create=True, return_value=dados):
            verificar_permissoes(5, mock.Mock(st_mode=modo, st_uid=dono), 999)

    def test_leitura_exclusiva_da_conta(self):
        self.validar(self.acl)
        self.validar(None, 0o400, 999)
        self.validar(None, 0o600, 999)

    def test_recusa_ampliacao_e_acl_invalida(self):
        for pos in (0, 14, 16, 22, 30, 38):
            alterada = bytearray(self.acl)
            alterada[pos] ^= 4
            with self.assertRaises(PermissionError):
                self.validar(alterada)
        for dados in (b"", self.acl[:-1], self.acl + bytes(8)):
            with self.assertRaises(PermissionError):
                self.validar(dados)
        for modo, dono in ((0o444, 0), (0o440, 999), (0o640, 0), (0o400, 100)):
            with self.assertRaises(PermissionError):
                self.validar(self.acl, modo, dono)
