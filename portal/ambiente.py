"""Isolamento da homologação local em Linux, sem acesso ao RDS."""
import os
import re
import stat
import struct
from pathlib import Path


def externo(caminho, projeto):
    raiz = Path(caminho)
    if not raiz.is_absolute() or raiz.resolve(strict=True).is_relative_to(projeto.resolve()):
        raise PermissionError
    if raiz.is_symlink() or not raiz.is_dir():
        raise PermissionError
    return raiz


def acl_systemd(dados, uid):
    """Formato Linux posix_acl_xattr v2. Só root e o UID do serviço podem ler."""
    if len(dados) != 44 or int.from_bytes(dados[:4], "little") != 2 or uid <= 0:
        return False
    # Cada entrada contém tipo, permissões e UID/GID (indefinido para os demais).
    indef = 0xffffffff
    return list(struct.iter_unpack("<HHI", dados[4:])) == [
        (0x01, 4, indef),  # dono
        (0x02, 4, uid),    # usuário nomeado
        (0x04, 0, indef),  # grupo proprietário
        (0x10, 4, indef),  # máscara
        (0x20, 0, indef),  # demais usuários
    ]


def verificar_permissoes(fd, info, uid):
    modo = stat.S_IMODE(info.st_mode)
    if info.st_uid == uid and modo in (0o400, 0o600):
        return
    if info.st_uid == 0 and modo == 0o440 and hasattr(os, "getxattr"):
        if acl_systemd(os.getxattr(fd, "system.posix_acl_access"), uid):
            return
    raise PermissionError


def ler_chave(pasta, projeto):
    etapa = "diretório"
    try:
        arquivo = externo(pasta, projeto) / "django-key"
        etapa = "arquivo"
        if not stat.S_ISREG(arquivo.lstat().st_mode):
            raise PermissionError
        with arquivo.open("rb") as entrada:
            fd = entrada.fileno()
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise PermissionError
            if os.name == "posix":
                etapa = "permissões"
                verificar_permissoes(fd, info, os.geteuid())
            etapa = "leitura"
            valor = entrada.read(130)
        etapa = "formato"
        if not re.fullmatch(rb"[0-9a-f]{128}\n?", valor):
            raise ValueError
        return valor.strip().decode("ascii")
    except (OSError, ValueError, RuntimeError):
        raise RuntimeError(f"Credencial externa recusada ({etapa}).") from None


def ambiente_servico(projeto):
    if os.name != "posix" or os.geteuid() == 0:
        raise RuntimeError("Use uma conta de serviço Linux sem privilégios.")
    os.umask(0o077)
    chave = ler_chave(os.environ.get("CREDENTIALS_DIRECTORY", ""), projeto)
    raiz = externo(os.environ.get("STATE_DIRECTORY", ""), projeto)
    for pasta in (raiz, raiz / "privado"):
        if pasta != raiz:
            pasta.mkdir(mode=0o700, exist_ok=True)
        info = pasta.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
                or stat.S_IMODE(info.st_mode) != 0o700):
            raise PermissionError("Diretório privado sem isolamento.")
    banco = raiz / "demo.sqlite3"
    if os.path.lexists(banco):
        info = banco.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
                info.st_uid != os.geteuid() or info.st_mode & 0o077):
            raise PermissionError("Banco sem isolamento.")
    return raiz, chave
