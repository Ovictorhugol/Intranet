# Intranet corporativa • Plano de abertura

23/12/2026 · Escopo, arquitetura e desenvolvimento local aprovados · [Quadro de acompanhamento](Quadro.html)

[Decisões, matriz de acesso e estimativas da etapa 1](Planejamento.html) · Execute `node --test Simulacao.test.cjs` para reproduzir o ensaio editorial fictício.

## Etapa 2 em andamento

A TI deverá executar o [roteiro de homologação](infraestrutura/README.md) no Hyper-V. O script de inventário é somente leitura por padrão. Os testes simulados não atestam a capacidade real do servidor.

## Prévia integrada de Links Úteis

Acesse [Links úteis](http://127.0.0.1:8052/links/) ou [Gestão de TI](http://127.0.0.1:8052/ti/links/). Se o serviço estiver parado, execute Abrir-Previa-Links.cmd na pasta IntranetNova. O protótipo integrado fica na porta 8052. O mural anterior continua na porta 8051.

1. Consulte os 11 links locais em duas categorias. Os endereços são os do arquivo de exemplo e podem levar a serviços reais. A prévia abre o destino apenas ao clicar.
2. Execute Codigo-TI.cmd e use o código em Gestão de TI. O código é descartável e vale cinco minutos. A sessão dura 15 minutos. Esse mecanismo só simula o perfil de TI na estação local. O editor de comunicados da prévia usa Codigo-Editor-Previa.cmd e não ganha permissão sobre links.
3. Use Novo link ou Editar. Ajuste categoria, endereço, ícone, descrição e público. Para um teste, use https://example.org/. Marque a opção de acesso rápido se quiser ver o atalho no mural.
4. Salvar rascunho preserva a versão anterior. Publicar na prévia atualiza a cópia local. Confira a visibilidade em janela privada. Para retirar um link, abra Editar e confirme Arquivar link. Para restaurar, edite e publique novamente. A lista de gestão mostra as últimas dez alterações.

A base separada fica em %LOCALAPPDATA%\\IntranetNova\\links-preview.sqlite3. Não existe sincronização ou acesso ao banco original. Em instalação nova, depois de instalar as dependências, use o Python do ambiente local com `previa.py migrate`, `previa.py loaddata demonstracao`, `previa.py amostra_links` e `previa.py test`. A carga inicial lê somente o JSON de exemplo do projeto vizinho. O serviço independe da pasta do Gerenciador depois dessa carga.

## Demonstração local

Em 23/12/2026, o solicitante aprovou escopo, arquitetura e início local. O solicitante confirmou a validação dos pontos de privacidade e acesso com o RH. Em 23/12/2026, o solicitante aprovou o encerramento da etapa 1 e o início da etapa 2. A demonstração usa dados fictícios e visual provisório. Nenhuma implantação corporativa foi autorizada por esse aceite.

Nesta máquina, execute Abrir-Local.cmd se o serviço estiver parado e acesse http://127.0.0.1:8051/ em Edge ou Chrome. Encerre com Ctrl+C no terminal do lançador. A API de leitura responde em /api/avisos/. A busca aceita q e o filtro tipo aceita noticia, servico ou evento. O mural e a API são de leitura geral sem login. Somente o painel local permite alterar os destaques de avisos já publicados. A prévia bloqueia acesso de outras máquinas e não aceita uploads.

### Carrossel de destaques

Por padrão, a página inicial apresenta os três avisos gerais publicados mais recentes que estejam dentro da vigência no momento da consulta. A navegação é manual por botões, setas do teclado com o foco no carrossel ou gesto horizontal. O carrossel fica oculto ao pesquisar ou filtrar por categoria. Com um único aviso, os botões desaparecem. Se a seleção manual perder um aviso por vencimento, retirada ou alteração de público, ele deixa de aparecer na próxima consulta. Quando não restar nenhum destaque válido, voltam os três mais recentes.

### Testar a escolha dos destaques

1. Com o serviço ativo, abra [Área editorial](http://127.0.0.1:8051/editor/). O link também fica no rodapé do mural.
2. Execute `Codigo-Editor.cmd` neste computador. Use o código exibido e feche o terminal do código. Ele expira em cinco minutos, só pode ser usado uma vez e substitui o código anterior ainda não utilizado.
3. Preencha as posições em ordem, sem repetir avisos. Salve e abra o mural em outra aba. Para restaurar a seleção automática, salve as três posições vazias.
4. Clique em **Sair** ao terminar. A sessão expira em até 15 minutos. Se outra aba salvar primeiro, recarregue o painel antes de tentar novamente.

Este fluxo simula um único editor. Qualquer pessoa com acesso ao perfil local capaz de executar o comando pode obter um código. Use apenas dados fictícios em uma estação individual. O código fica visível no terminal e apenas seu resumo é gravado no SQLite externo. As mudanças registram data, ordem e identidade fictícia. Não há identificação corporativa nem permissões por setor nesta prévia. Remover o fluxo local e validar Entra ID, grupos e MFA antes de qualquer uso corporativo.

Para atualizar uma instalação anterior, pare o serviço, execute `& "$env:LOCALAPPDATA\IntranetNova\venv\Scripts\python.exe" manage.py migrate` na pasta IntranetNova e inicie Abrir-Local.cmd. Preserve a base existente sem recarregar os exemplos.

### Instalação local limpa em Windows com Python 3.14

Em uma instalação nova sem banco de demonstração anterior, na raiz do projeto, execute no PowerShell.

~~~powershell
$base = Join-Path $env:LOCALAPPDATA 'IntranetNova'
python -m venv "$base\venv"
$py = "$base\venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py manage.py migrate
& $py manage.py loaddata demonstracao
& $py manage.py test
.\Abrir-Local.cmd
~~~

O SQLite de demonstração fica em %LOCALAPPDATA%\IntranetNova\demo.sqlite3. A chave local é efêmera e gerada em memória. A carga inicial usa IDs fixos e deve ser feita apenas em banco novo. Não reutilizar essas configurações em produção. PostgreSQL, Entra ID e inspeção de arquivos permanecem no plano de implantação.

## 1. Resumo do escopo

Centralizar a comunicação e os serviços da empresa em uma intranet fullstack na rede interna. Em cada nova aba, qualquer colaborador poderá consultar conteúdo geral sem login. Com sessão corporativa validada, o servidor filtrará avisos, eventos, indicadores, documentos e busca por unidade, setor, cargo e grupo. Sem identidade confiável, somente o conteúdo geral ficará visível.

A TI tem controle total. O RH publica diretamente nos nove módulos aprovados e apenas consulta links. Sem nomeações individuais por enquanto. Edição requer conta individual autorizada via Entra ID. Contas compartilhadas acessam somente conteúdo geral. Ramais ficam excluídos e holerites foram adiados. Indicadores terão fonte, responsável, público e data de atualização. Dados clínicos e acesso externo ficam fora da proposta inicial.

A solução inclui interface responsiva e acessível, servidor de aplicação, banco de dados, armazenamento privado, pesquisa, auditoria, recuperação e operação. O primeiro lançamento atenderá pelo menos 150 colaboradores somente na rede interna, em VM Linux exclusiva no Hyper-V existente. Capacidade do Hyper-V confirmada pelo solicitante. Orçamento adicional de R$ 0, usando recursos existentes e código aberto. A intranet será um canal opcional. Cada setor preserva os documentos originais. Backup e garantias de recuperação ficam adiados. Dados pessoais exigem identificação individual, exceto aniversários no mural geral interno sob as condições da seção 1.3.

## 2. Estrutura Analítica do Projeto

O solicitante responde pelas aprovações técnicas e funcionais. TI, RH e demais áreas contribuem com os testes. Cada pacote tem um responsável proposto, tarefas e testes no quadro. A etapa seguinte só pode começar quando todos os pacotes anteriores estiverem concluídos com evidências, testes aprovados, zero erros abertos e referência de aceite. Qualquer regressão reabre a etapa e suspende as seguintes. O quadro verifica o registro. A automação de implantação deverá aplicar a mesma regra na etapa 2.

| Etapa | Pacotes de trabalho | Critério de saída |
|---|---|---|
| 1. Planejamento e governança | 1.1 Escopo e EAP<br>1.2 Governança editorial<br>1.3 Identidades e privacidade<br>1.4 Viabilidade e riscos | O solicitante aprova escopo, responsáveis, riscos e orçamento |
| 2. Infraestrutura e base fullstack | 2.1 Ambientes e rede<br>2.2 Aplicação e banco<br>2.3 Segredos e entrega contínua<br>2.4 Preservação dos originais | TI valida isolamento, aplicação e acesso aos originais |
| 3. Identidade e autorização | 3.1 Login corporativo<br>3.2 Leitura em novas abas<br>3.3 Permissões por área<br>3.4 Trilha de auditoria | Segurança comprova isolamento por área e encerramento de sessão |
| 4. Documentos e arquivos seguros | 4.1 Recepção e quarentena<br>4.2 Inspeção de arquivos<br>4.3 Entrega protegida<br>4.4 Repositório versionado | Segurança libera anexos apenas após ensaios em ambiente isolado |
| 5. Portal e serviços | 5.1 Mural e ciclo editorial<br>5.2 Agenda e pessoas<br>5.3 Serviços e indicadores<br>5.4 Busca global e FAQ<br>5.5 Interface acessível | Áreas validam conteúdo, pesquisa e jornadas por perfil |
| 6. Homologação e piloto | 6.1 Segurança integrada<br>6.2 Desempenho e compatibilidade<br>6.3 Republicação e reversão<br>6.4 Piloto por setor | O solicitante aceita o piloto após testes das áreas sem erros abertos |
| 7. Lançamento e operação | 7.1 Preparação da produção<br>7.2 Publicação interna<br>7.3 Estabilização<br>7.4 Manutenção e transição | O solicitante aceita a operação após a primeira semana e a verificação dos originais |

## Decisões para o início

- O solicitante confirmou a disponibilidade para a VM de 2 vCPUs, 6 GiB e 60 GiB. Medir o desempenho na homologação. Prioridade máxima sem novas aquisições ou data contratual.
- O solicitante adiou formalmente o backup e aceitou o risco de perda integral sem prazo de restabelecimento. As metas de 24 h e 8 h ficam suspensas. Os setores preservam os originais fora da intranet, por exemplo na pasta compartilhada existente.
- O RH mantém o diretório e atende aos pedidos de retirada de foto ou aniversário. A proposta dispensa autorização individual prévia para foto na área identificada, sujeita à validação de privacidade e direito de imagem. A exceção sem login é o bloco de aniversariantes. Ver os limites propostos em [Planejamento](Planejamento.html).
- Repositório informado no GitHub com visibilidade pública na consulta de 23/12/2026. O solicitante autorizou o envio do projeto ao repositório público. Não incluir dados reais, configurações privadas, credenciais ou bancos no Git.
- A meta proposta para busca é até dois segundos em 95% das consultas sob o pico aprovado. Falhas em autorização, inspeção ou republicação controlada impedem a liberação.
- Até homologar o processo de quarentena, inspeção e reconstrução, manter uploads desativados. A busca só pode indexar conteúdo aprovado. A exclusão pelo Git complementa os controles do cofre, da revisão e da automação. Nenhum controle isolado elimina todo o risco.

## Especificação do Entra ID para a etapa 3

[Modelo de registro](Entra.application.template.json) para criação de aplicação Web pelo Microsoft Graph. Ainda sem vínculo com locatário. Usar registros distintos por ambiente. Substituir o endereço reservado .invalid pela URL HTTPS exata do retorno e registrar a aplicação e seu principal de serviço. Cadastrar somente a parte pública do certificado. Manter chave privada no cofre externo e injetar identificadores de aplicativo e locatário na implantação.

Atribuir papéis aos usuários ou grupos autorizados conforme licenciamento e conferir sincronização do AD. Usar biblioteca OIDC mantida, fluxo de código com PKCE, state e nonce. Validar assinatura, emissor, público, validade e locatário. Vincular a identidade por tid e oid. Consultar vínculo setorial aprovado separadamente dos papéis. Exigir MFA para usuários autorizados a editar. Ausência de vínculo ou grupos inconclusivos impede acesso restrito. Nunca confiar em nome de usuário enviado pelo navegador. Contas coletivas têm apenas leitura geral. Encerrar sessões individuais ao trocar de turno.

Referências para implantação incluem [registro no Graph](https://learn.microsoft.com/en-us/graph/api/application-post-applications?view=graph-rest-1.0), [papéis do Entra](https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps), [fluxo de autorização](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow), [proteção de uploads](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) e [gestão de segredos](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).
