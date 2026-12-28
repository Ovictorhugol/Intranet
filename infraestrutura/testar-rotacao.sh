#!/bin/bash
set -euo pipefail
set +x
sudo -v
for conta in intranet-ensaio nobody; do
  sudo -u "$conta" /usr/bin/python3 -I -c '
try:
    with open("/etc/credstore.encrypted/intranet-ensaio.cred", "rb"):
        raise SystemExit("FALHA: abertura permitida")
except PermissionError:
    print("Abertura recusada para", __import__("sys").argv[1])
' "$conta"
done
tmp=$(sudo mktemp -d /run/intranet-rotacao.XXXXXXXX)
limpar() {
  sudo rm -f -- "$tmp/a" "$tmp/b"
  sudo rmdir -- "$tmp"
}
trap limpar EXIT
for nome in a b; do
  /usr/bin/python3 -I -c 'import secrets; print(secrets.token_hex(64))' |
    sudo systemd-creds encrypt --name=django-key --with-key=host - "$tmp/$nome"
done
testar() {
  sudo systemd-run --wait --pipe --collect --quiet --expand-environment=no \
    -p User=intranet-ensaio -p Group=intranet-ensaio \
    -p PrivateNetwork=yes -p NoNewPrivileges=yes -p ProtectHome=yes \
    -p ProtectSystem=strict -p LimitCORE=0 \
    -p "LoadCredentialEncrypted=django-key:$tmp/$1" \
    /opt/intranet-ensaio/venv/bin/python -IB -c '
import os, sys
from pathlib import Path
from django.core.signing import Signer, BadSignature
root = Path("/opt/intranet-ensaio")
sys.path.insert(0, str(root))
from portal.ambiente import ler_chave
key = ler_chave(os.environ["CREDENTIALS_DIRECTORY"], root)
s = Signer(key=key, fallback_keys=[])
if sys.argv[1] == "emitir":
    print(s.sign("ensaio"))
else:
    anterior = sys.stdin.readline().strip()
    try:
        valido = s.unsign(anterior) == "ensaio"
    except BadSignature:
        valido = False
    if valido != (sys.argv[1] == "confirmar"):
        raise SystemExit("FALHA na validacao do marcador")
    if s.unsign(s.sign("novo")) != "novo":
        raise SystemExit("FALHA na assinatura atual")
' "$2"
}
marcador=$(testar a emitir)
testar a confirmar <<< "$marcador"
echo "OK: primeira credencial validada"
testar b trocar <<< "$marcador"
echo "OK: nova credencial aceita e assinatura antiga recusada"
