# Ensaio isolado no Ubuntu

Usar apenas na VM de homologação. Este pacote não publica HTTP, não usa o RDS e não libera anexos. A conta de serviço local usa um banco SQLite de teste em /var/lib/intranet-ensaio. O serviço recebe uma chave descartável pelo systemd. O modo host depende da proteção da própria VM e não substitui um cofre externo de produção.

## Preparar

Na pasta extraída do pacote, conferir a versão do Python, a disponibilidade de venv, systemd e se os nomes de usuário, grupo e caminhos estão livres. Se algum recurso já existir, revisar seu proprietário e sua finalidade antes de instalar. Não substituir serviços, usuários ou arquivos existentes.

```bash
python3 --version
python3 -m venv --help >/dev/null
systemd-creds --version
getent passwd intranet-ensaio
getent group intranet-ensaio
for p in /opt/intranet-ensaio /var/lib/intranet-ensaio /etc/systemd/system/intranet-ensaio.service /etc/credstore.encrypted/intranet-ensaio.cred; do
  if test -e "$p" || test -L "$p"; then echo "Ocupado $p"; fi
done
```

## Instalação inicial

Somente em ambiente livre. A instalação do Python ocorre em um ambiente virtual dedicado. A conta de serviço não pode gravar no código. Executar o bloco inteiro. O processo não habilita inicialização automática.

```bash
(
set -eu
test -f infraestrutura/intranet-ensaio.service
test -f portal/ensaio.py
for p in /opt/intranet-ensaio /var/lib/intranet-ensaio /etc/systemd/system/intranet-ensaio.service /etc/credstore.encrypted/intranet-ensaio.cred; do
  sudo test ! -e "$p" && sudo test ! -L "$p" || exit 1
done
sudo useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin intranet-ensaio
sudo mkdir -m 755 /opt/intranet-ensaio
sudo cp -R portal requirements.txt /opt/intranet-ensaio/
sudo chmod -R u=rwX,go=rX /opt/intranet-ensaio
sudo python3 -m venv /opt/intranet-ensaio/venv
sudo /opt/intranet-ensaio/venv/bin/python -m pip install --only-binary=:all: -r /opt/intranet-ensaio/requirements.txt
sudo systemd-analyze verify "$PWD/infraestrutura/intranet-ensaio.service"
sudo mkdir -p /etc/credstore.encrypted
sudo -v
python3 -c 'import secrets; print(secrets.token_hex(64))' | sudo systemd-creds encrypt --name=django-key --with-key=host - /etc/credstore.encrypted/intranet-ensaio.cred
sudo install -m 0644 infraestrutura/intranet-ensaio.service /etc/systemd/system/intranet-ensaio.service
sudo systemctl daemon-reload
if ! sudo systemctl start intranet-ensaio.service; then
  sudo journalctl -b -u intranet-ensaio.service -n 60 --no-pager -o cat
  exit 1
fi
)
```

Em caso de falha, interromper aqui. Consultar o diário sem repetir a instalação ou gerar outra credencial. Remover quaisquer dados sensíveis antes de compartilhar o erro.

## Evidências

```bash
sudo systemctl start intranet-ensaio.service
sudo journalctl -u intranet-ensaio.service -n 20 --no-pager
sudo stat -c '%a %U %n' /var/lib/intranet-ensaio{,/privado,/demo.sqlite3}
sudo -u nobody stat /var/lib/intranet-ensaio/demo.sqlite3
```

Confirmar marcador criado na primeira execução e persistente na segunda. Diretórios devem mostrar 700, arquivo 600 e dono intranet-ensaio. Verificar que nobody existe e que a recusa é de permissão. Repetir após reinício autorizado da VM. Não concluir o aceite com base apenas no reinício do serviço. Não enviar credenciais ou arquivos do diretório privado.

## Rotação

Para testar a troca com dados fictícios, usar uma segunda unidade temporária ou cópia isolada do ensaio com nova credencial. Verificar recusa quando a credencial estiver ausente ou inacessível e confirmar que a credencial anterior deixa de validar assinaturas. Não executar migrações no RDS.
