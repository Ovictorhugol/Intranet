"""Verifica uma fotografia do índice Git e gera uma prévia local opcional."""
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZIP_DEFLATED

PROIBIDO = re.compile(
    r"(^|/)(\.env[^/]*|secrets?|media|\.ssh|\.aws|\.pgpass|pgpass\.conf|id_rsa|id_ecdsa|id_ed25519|credential[.]secret|django-key|"
    r"credentials?(\.[^/]*)?)(/|$)|\.(env|cred|ppk|key|pem|pfx|p12|jks|sqlite\w*|db|dump|bak|log|kdbx)$", re.I)
SUSPEITO = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|"
    r"\b(?:postgres(?:ql)?|https?)://[^/\s:@]+:[^/\s@]+@|"
    r"\b(?:gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_\w{40,}|AKIA[A-Z0-9]{16})|"
    r"""(?:password|senha|pgpassword|client_secret|secret_key|api_key|access_token|refresh_token|private_token)["']?\s*[:=]\s*"""
    r"""(?:["'][^"'\r\n]+["']|[a-z0-9_./+=!@%-]{6,}(?![\w.(]))""", re.I)


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def verificar():
    tree = git("write-tree").decode().strip()
    itens = []
    for linha in git("ls-tree", "-rz", tree).split(b"\0"):
        if not linha:
            continue
        meta, nome = linha.split(b"\t", 1)
        modo, _, oid = meta.split()
        nome = nome.decode()
        caminho = PurePosixPath(nome)
        if (modo not in (b"100644", b"100755") or PROIBIDO.search(nome)
                or "\\" in nome or ".." in caminho.parts or caminho.is_absolute()):
            raise ValueError("tipo ou nome")
        dados = git("cat-file", "blob", oid.decode())
        if caminho.suffix.lower() == ".png" and dados.startswith(b"\x89PNG\r\n\x1a\n"):
            texto = dados.decode("latin1")
        else:
            texto = dados.decode("utf-8-sig")
            if "\0" in texto:
                raise ValueError("binário")
        if SUSPEITO.search(texto) or SUSPEITO.search(nome):
            raise ValueError("conteúdo")
        if (nome in {"manage.py", "previa.py", "requirements.txt", "infraestrutura/intranet-ensaio.service", "infraestrutura/Ensaio.md"} or
                (caminho.parts[0] in {"atalhos", "portal"} and
                 caminho.suffix in {".py", ".html", ".js", ".css", ".png", ".json"})):
            itens.append((nome, dados))
    return itens


if __name__ == "__main__":
    try:
        itens = verificar()
        if len(sys.argv) == 2:
            destino = Path(sys.argv[1]).resolve()
            if destino.is_relative_to(Path.cwd().resolve()) or destino.suffix != ".zip":
                raise ValueError("destino")
            with ZipFile(destino, "x", compression=ZIP_DEFLATED) as pacote:
                for nome, dados in itens:
                    pacote.writestr(nome, dados)
        elif len(sys.argv) != 1:
            raise ValueError("argumentos")
    except (ValueError, OSError, subprocess.CalledProcessError):
        sys.exit("Entrega bloqueada. Revise o índice, os tipos de arquivo, possíveis segredos e o destino.")
    print("Índice verificado.")
