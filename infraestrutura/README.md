# Etapa 2 · Homologação da intranet

23/12/2026 · Cartão 05 em andamento. O solicitante confirmou a VM INTRANET em execução após criação manual. A captura confirma o login no Ubuntu Server 26.04.1 LTS. O solicitante informou 2048 MB de RAM. A porta 22 respondeu com identificação SSH à estação sem login remoto. Não executar -Criar para esta VM. Intranet-HML é apenas o nome de exemplo do roteiro de provisionamento. Os comandos abaixo destinam-se ao servidor Hyper-V administrado pela TI. A estação de desenvolvimento é Windows 11 Pro sem módulo Hyper-V. O Ubuntu mostrou um processador disponível, 1,6 GiB de RAM visível e 2 GiB de swap. Um disco de 140 GiB contém a raiz lógica de 69 GiB. O comando vgs confirmou mais 69 GiB livres no grupo LVM. Manter essa capacidade sem alocação por enquanto. Conferir modo de inicialização, isolamento e rede. A referência de 6 GiB abaixo foi planejada para homologação completa. Manter uploads desativados até validar o dimensionamento e a inspeção.

### Conferência da VM existente no console Ubuntu

~~~bash
nproc
free -h
lsblk -o NAME,SIZE,TYPE,MOUNTPOINTS
sudo cloud-init status --long
sudo vgs -o vg_name,vg_size,vg_free
if [ -d /sys/firmware/efi ]; then echo UEFI; else echo BIOS; fi
ip -4 -brief address show eth0
ip -4 route show default
if [ -f /run/reboot-required ]; then echo "Reinicialização solicitada"; fi
~~~

Em 23/12/2026, a interface e a rota padrão estavam ativas via DHCP. O cloud-init estava desativado por arquivo marcador, sem erros reportados. O UFW estava inativo. Não havia pedido de reinicialização. A conclusão de todas as atualizações ainda não foi verificada.

~~~bash
networkctl status eth0 --no-pager
resolvectl dns eth0
timedatectl status
~~~

Em 23/12/2026 o solicitante confirmou a reserva DHCP da VM no SonicWall. Posteriormente, o solicitante confirmou a mudança para IPv4 estático no Ubuntu. Preservar a reserva desse endereço no DHCP para evitar conflitos. O SSH voltou a responder à estação após a alteração. A porta SSH respondeu sem autenticação. A configuração do nome foi adiada pelo solicitante. Manter valores internos fora do repositório.

Quando o DNS for retomado, verificar as zonas e criar uma entrada A apenas no DNS interno para o nome escolhido. Preservar a resolução dos demais nomes do domínio e não publicar o endereço privado na zona pública. Repetir a consulta a partir de uma estação corporativa e verificar se o endereço corresponde à VM antes do teste de HTTPS. O solicitante confirmou quatro faixas de acesso web e informou que não há rede exclusiva da TI. Usar apenas as faixas aprovadas, sem ampliar a permissão para a sub-rede inteira da VM. Reservar HTTPS para a intranet e HTTP apenas para eventual redirecionamento.

Para SSH, propor uma regra por estação autorizada da TI com IPv4 individual reservado. A reserva do servidor não reserva o IP de quem o administra. Não liberar endereços compartilhados por tradução de rede. Manter autenticação individual no SSH. A lista de estações e endereços deve permanecer em inventário interno.

Antes de ativar o UFW, manter o console do Hyper-V disponível. Abrir uma sessão SSH individual a partir de uma estação administrativa e conferir o primeiro campo de `echo "$SSH_CONNECTION"` na VM. Se a origem observada estiver fora do intervalo esperado, verificar o roteamento e eventual tradução de endereços. Conferir regras pré-existentes com `sudo ufw show added`. Após a configuração, testar uma nova sessão administrativa e a recusa de uma nova conexão SSH de origem não autorizada. Não registrar endereços no repositório.

O console indicou atualizações pendentes. Conferir a saída de `sudo apt update` antes de prosseguir com `sudo apt upgrade`. Não publicar dados de rede, chaves ou credenciais no quadro. As seções de criação a seguir são apenas referência para um ambiente novo.

## 1. Inventário sem alterações

No host Hyper-V, abra PowerShell com as permissões de administração da virtualização. Use os scripts desta pasta. Mantenha endereços internos, credenciais, identificadores da rede e dados do servidor fora do Git e do quadro público.

~~~powershell
.\Preparar-VM.ps1
~~~

A consulta usa a pasta de discos padrão do Hyper-V. Se o diretório não existir ou estiver em um ponto de montagem, indique com -Pasta um diretório local existente em volume com letra própria. Os caminhos a seguir são ilustrativos.

~~~powershell
$pasta = 'D:\VMs'
$iso = 'D:\ISO\ubuntu-server.iso'
.\Preparar-VM.ps1 -Pasta $pasta
.\Preparar-VM.ps1 -Pasta $pasta -Iso $iso -Criar -WhatIf
~~~

A configuração aprovada usa geração 2, dois processadores virtuais, 6 GiB de memória fixa e dois discos VHDX dinâmicos de 30 GiB cada. Comparar os valores disponíveis no pico com a carga das outras VMs. Reservar margem para o sistema do host, metadados, crescimento de discos e arquivos de estado. A verificação instantânea de CPU, RAM e disco não mede contenção ou desempenho.

## 2. Criação controlada

Usar imagem oficial do Ubuntu Server LTS compatível com geração 2 e verificar sua integridade e procedência antes da instalação. Confirmar caminhos, margem no host e a simulação acima antes de executar este comando, que grava no servidor.

~~~powershell
.\Preparar-VM.ps1 -Pasta $pasta -Iso $iso -Criar
~~~

A VM Intranet-HML deve aparecer desligada, com a ISO montada e sem comutador conectado. Não há instalação automática do Linux, abertura de portas nem criação de usuário. O script não substitui VM ou diretório de mesmo nome. Se houver erro parcial, verificar o inventário e os discos criados antes de qualquer intervenção.

~~~powershell
Get-VM -Name Intranet-HML | Select-Object Name, State, Generation, ProcessorCount, MemoryStartup
Get-VMHardDiskDrive -VMName Intranet-HML | Get-VHD | Select-Object VhdType, Size
Get-VMNetworkAdapter -VMName Intranet-HML | Select-Object SwitchName
Get-VMFirmware -VMName Intranet-HML | Select-Object SecureBoot, SecureBootTemplate
~~~

Pelo console do Hyper-V, conferir o disco de sistema na primeira posição e o segundo disco destinado aos dados. Instalar o servidor no disco de sistema, desmontar a ISO ao concluir e conferir a inicialização pelo disco. Não modificar VMs existentes.

## 3. Rede e isolamento para aceite do cartão 05

| Controle | Resultado que a TI deve registrar |
|---|---|
| Separação | Desenvolvimento local permanece em loopback. Homologação tem rede, base, dados fictícios e credenciais separados. Nenhuma conexão com o banco do Gerenciador. Produção permanece sem implantação. |
| Acesso | Selecionar comutador e VLAN de homologação já autorizados. Restringir administração às estações autorizadas da TI, HTTPS aos segmentos corporativos autorizados e não publicar banco, portas de desenvolvimento ou arquivos privados. |
| Nome e certificado | Reserva DHCP confirmada. Quando retomado o DNS interno, emitir certificado confiável para esse nome e registrar responsável, validade e teste de renovação. |
| Teste positivo | Em uma estação da rede permitida, verificar DNS e abrir uma página de teste via HTTPS sem ignorar avisos de certificado. |
| Teste negativo | Em uma estação de teste autorizada na rede de visitantes, confirmar que o mesmo serviço não pode ser acessado e conferir a regra aplicada no firewall. |
| Registro | Informar data, função do executor, parâmetros agregados, aprovação ou falha de cada cenário e referência interna da evidência. Não publicar IPs ou capturas do ambiente. |

As simulações locais em Testar-Planejamento.ps1 validam a lógica de decisão. A criação da VM e os testes das redes exigem evidências do ambiente real.

### Evidências e próximos testes de rede

Em 23/12/2026, a consulta de leitura a Enrollment Services no AD não retornou autoridade corporativa registrada. A estação e o usuário atual não tinham certificado pessoal para o nome proposto ou para o curinga do domínio. Isso não cobre outros servidores, certificados em cofres ou autoridades autônomas. Confirmar a emissão com o responsável por certificados. Não transmitir chaves privadas, PFX ou senhas.

Para testar a separação do Wi-Fi de clientes, manter o Nginx ativo com a página padrão. Usar um equipamento autorizado, sem VPN, outra rede ou dados móveis. Confirmar que a internet funciona. Testar o mesmo endereço HTTP em janela privada pela rede corporativa e pela rede de clientes. Registrar horário, rede e resultado. Uma resposta HTTP, inclusive erro 403 ou redirecionamento, exige verificar a origem da resposta. Confirmar nos registros do firewall. Repetir o ensaio com HTTPS quando o serviço estiver disponível.

### Cartão 06 · PostgreSQL no Amazon RDS

**23/12/2026 · Instância compartilhada congelada por decisão do solicitante.** Não conectar, consultar, executar scripts, migrar, habilitar logins ou alterar permissões no RDS. Preservar o Gerenciador de Links e os demais sistemas. Usar somente ambiente local isolado com dados fictícios para desenvolvimento.

Os registros abaixo são históricos. As instruções anteriores estão suspensas. No cartão 26, antes da publicação, retomar com a TI a revalidação do isolamento e dos privilégios efetivos. Aguardar liberação expressa para acessar a instância.

<details>
<summary>Histórico técnico anterior ao congelamento</summary>


23/12/2026 · A estação confirmou o banco intranet em consulta somente leitura, PostgreSQL 18.3 e TLS 1.3 com validação da cadeia e do nome do servidor. Usar a instância existente. Dispensar a instalação do servidor PostgreSQL na VM. DNS e HTTPS da aplicação continuam pendentes no cartão 05.

23/12/2026 · A consulta final pela VM retornou intranet com a conta administrativa e sslmode=verify-full após falhas de autenticação. Manter a [cadeia oficial do RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html). Conferir a origem permitida no grupo de segurança. Não abrir a porta do banco para entrada na VM.

Antes de criar perfis, verificar os nomes propostos na instância e o esquema no banco de destino. Executar pelo psql em sessão somente leitura.

```sql
SELECT current_database() AS banco, current_user AS usuario,
       rolcreaterole AS pode_criar_perfis,
       has_database_privilege(current_database(), 'CREATE') AS pode_criar_esquema,
       to_regrole('intranet_app') IS NOT NULL AS app_existe,
       to_regrole('intranet_migrator') IS NOT NULL AS migrador_existe,
       to_regnamespace('intranet') IS NOT NULL AS esquema_existe
FROM pg_roles WHERE rolname = current_user;
```

Se algum nome existir, verificar sua finalidade antes de qualquer alteração. Separar execução e migrações, manter credenciais externas ao projeto e testar permissões efetivas. O acesso administrativo não valida isolamento, armazenamento privado ou persistência após reinício.

23/12/2026 · Consulta da VM confirmou os dois privilégios administrativos e os três nomes disponíveis. O administrador executou [perfis.sql](perfis.sql) no RDS. Não repetir. Ambos os perfis estão sem login e sem CREATE no esquema public. Apenas o migrador entre os dois possui CREATE no esquema intranet.

A captura indica CONNECT em sete outros bancos por perfil. Executar [diagnostico-connect.sql](diagnostico-connect.sql) em intranet para identificar as origens sem listar nomes de bancos. Um mesmo banco pode aparecer em várias origens. O privilégio CONNECT por si só não comprova leitura de tabelas. Manter NOLOGIN enquanto se avalia o isolamento. Preservar as permissões dos demais sistemas. Não revogar privilégios de PUBLIC na instância compartilhada sem avaliar os impactos.

23/12/2026 · Diagnóstico executado. Para cada perfil, a única origem retornada foi PUBLIC em sete outros bancos. Os [privilégios são cumulativos](https://www.postgresql.org/docs/18/sql-revoke.html). Revogar CONNECT apenas dos perfis não remove a concessão pública. Manter NOLOGIN e preservar os outros bancos. Não repetir o provisionamento no RDS.

Para exigir isolamento de conexão sem modificar os demais bancos, avaliar uma instância exclusiva já disponível ou uma instalação dedicada na VM após verificar recursos. Esta alternativa depende de decisão técnica. Antes de liberar a aplicação, comprovar acesso ao destino com o perfil adequado, isolamento dos demais sistemas e restrições de criação e leitura. O diagnóstico não testou acesso a tabelas.

</details>

### Cartões 06 e 07 · Ensaios locais

Na raiz da IntranetNova, com o Python do ambiente Django, executar `python infraestrutura/testar_entrega.py -v` para recriar uma base SQLite temporária e testar a proteção do índice em um repositório descartável. A prévia recusa armazenamento de anexos. O ensaio entre processos não cobre reinício da VM.

O hook pre-commit desta cópia Windows chama `infraestrutura/entrega.py` pelo ambiente virtual externo. Conferir com `git hook run pre-commit`. O hook fica em .git/hooks e precisa ser instalado em cada nova cópia. Para verificar o índice manualmente, usar `python infraestrutura/entrega.py`. Para gerar a prévia local, adicionar como argumento o caminho de um arquivo ZIP novo fora do repositório. Apenas o conteúdo do índice participa do pacote. Preparar as alterações pretendidas antes de empacotar.

As regras cobrem nomes sensíveis, formatos restritos e padrões comuns de credenciais. A saída do verificador omite o conteúdo dos arquivos. A checagem local pode ser contornada e não cobre todo segredo, histórico Git ou logs externos. A rotação local foi ensaiada com chaves descartáveis. A validação em cofre externo continua pendente. Não publicar este pacote de demonstração em produção.

### Proteção da entrega e dos registros

Em 28/12/2026, a avaliação do disco do Hyper-V e do TPM passou para o cartão 26. Antes da produção, conferir a proteção do volume e da chave do host. Preservar o RDS sem consultas ou mudanças.

A rotina em .github/workflows/verificar.yml está preparada para push e pull request. Ela lê o repositório sem conservar credenciais do checkout, verifica o índice, testa a prévia e gera um ZIP temporário sem publicá-lo. A [primeira execução remota](https://github.com/Ovictorhugol/Intranet/actions/runs/52380003178) passou no commit 09a2786. A exigência do resultado na proteção da branch ainda precisa ser verificada. Uma verificação posterior ao envio não evita que um segredo chegue ao histórico remoto. Manter o hook local e revisar as alterações antes do envio.

Os logs operacionais do Django exibem data, nível, componente e código HTTP quando disponível. Mensagens livres, URLs e exceções são omitidas. Essa escolha limita o diagnóstico por logs. Saídas diretas de comandos, rastreamentos de inicialização e logs do Nginx exigem revisão separada. Emitir os códigos descartáveis das prévias pelo terminal interativo. A linha de comando recusa saída redirecionada.

## 4. Originais dos documentos

Para o cartão 08, levantar por setor a função responsável, a referência interna da pasta dos originais, quem pode ler e alterar, e como localizar a versão vigente. Manter o inventário real em local interno restrito. Na republicação, comparar versão e responsável, repetir inspeção do arquivo e revalidar o público antes de publicar. Com a intranet indisponível, testar uma amostra fictícia com um perfil autorizado e outro sem acesso. Registrar as duas respostas separadamente. Esse ensaio não testa restauração de backup.

## Referências de administração

Consultar [New-VM](https://learn.microsoft.com/en-us/powershell/module/hyper-v/new-vm), [Set-VMFirmware](https://learn.microsoft.com/en-us/powershell/module/hyper-v/set-vmfirmware) e [Get-Volume](https://learn.microsoft.com/en-us/powershell/module/storage/get-volume) na documentação da Microsoft.
