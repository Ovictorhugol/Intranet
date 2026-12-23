# Links Úteis Donato na intranet

23/12/2026 · Estudo de viabilidade do cartão 19 · Sem conexão à produção

## Decisão após o estudo

O objetivo informado em 23/12/2026 é substituir o Gerenciador futuramente. A prévia em [Links úteis](http://127.0.0.1:8052/links/) inclui [gestão própria da TI](http://127.0.0.1:8052/ti/links/). A demonstração usa apenas uma cópia de 11 entradas gerais de src/catalog.initial.json e dos PNGs correspondentes. As mudanças ficam isoladas em SQLite local. A proposta inicial de consulta ao catálogo abaixo serve apenas como alternativa para uma transição futura e não foi ativada.

Antes de qualquer substituição, planejar a migração e reconciliação de IDs, histórico, imagens e regras de grupos, definir a data de corte e validar o retorno ao aplicativo atual. A prévia não migra usuários, não abre pastas Windows e não conecta ao AD ou ao RDS.

## Recomendação inicial

Manter o Gerenciador como cadastro oficial. A TI continua publicando pelo painel existente. A intranet consulta a versão publicada e apresenta os acessos rápidos na página inicial e a lista completa em /links/. A pesquisa global deve encontrar os mesmos resultados permitidos por nome, descrição, categoria ou endereço, ignorando acentos. Usar o identificador estável para os atalhos e oferecer ordenação A–Z e Z–A.

| Fonte disponível no código | Uso proposto |
|---|---|
| GET /api/links sem parâmetros | Primeira entrega com links gerais, se a API estiver disponível na rede interna por HTTPS |
| GET /api/v2/links | Catálogo com regras de grupo. Somente o servidor da intranet deve receber o conteúdo completo. Confirmar controle de acesso à origem antes de usar. |
| PostgreSQL, visões published_catalog e published_catalog_v2 | Alternativa para implantação que já lê o RDS diretamente. Usar conta exclusiva de leitura da visão necessária, conexão validada e segredo externo. |

Confirmar com a TI qual é a fonte ativa. A configuração de navegador do repositório não define uma URL de sincronização. Os dois JSON locais contêm 11 entradas web gerais e duas categorias cada. Não usar esses arquivos como inventário de produção.

## Como preservar o acesso por grupo

- O Gerenciador usa identificadores de segurança do AD (SIDs). Mapear os grupos sincronizados do Entra aos SIDs com dados verificados. Um grupo correspondente basta para um link adicional. Não conceder edição por pertencer a um grupo de leitura.
- Sem sessão individual válida, em conta compartilhada ou com grupos inconclusivos, retornar somente links gerais. Filtrar no Django antes de montar HTML, API, resultados, sugestões, ícones e contagens. Não enviar o catálogo bruto nem persistir links privados no navegador.
- Rejeitar regras desconhecidas. Validar destinos e ícones. Liberar somente destinos web aprovados, sem credenciais embutidas. Tratar referências a arquivos e pastas de rede pelo aplicativo Windows, que já possui abertura nativa.
- Conferir versão e esquema na sincronização. Em erro de atualização, sinalizar indisponibilidade e suspender dados restritos sem validação vigente. Manter o mural independente do catálogo.

## Evidências e validação futura

Leitura de src/App.tsx, src/data.ts, src/catalog.ts, server/app.mjs, server/compatibility.mjs, server/public/audience.mjs e src-tauri/src/catalog.rs do Gerenciador. Cinco verificações locais com dados fictícios passaram. Foram conferidos a remoção do link restrito e do ícone exclusivo na visão geral, a ausência de acesso sem grupo ou com grupo diferente e o acesso com SID correspondente.

Antes de liberar, publicar e retirar um link em homologação, confirmar a atualização nos dois canais, testar dois setores, conta coletiva e troca de turno. Conferir indisponibilidade da origem e vínculos revogados. A reversão mantém o aplicativo Windows em uso e restaura os atalhos atuais. Nenhum desses testes corporativos foi executado.
