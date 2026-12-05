# Aeris Redesign 3.0 — progresso verificável

Atualizado em 05/12/2026. Branch `development/aeris-redesign-3`. O [roadmap oficial](redesign-3-roadmap.md) contém o escopo e os critérios. Situação de código-fonte e homologação registradas por etapa.

| Marco | Situação | Evidência ou dependência |
| --- | --- | --- |
| M00 | Base documental concluída | Roadmap e hash do protótipo privado |
| M01 | Tela inicial, navegação, Ajuda e amostras de Aparência revisadas com o HTML aprovado | [Relatório](redesign-3-m01-evidence.md). Revisão das demais telas, acessibilidade no cliente e aceitação de arquitetura pendentes. |
| M02 | Fonte verificada | [Relatório](redesign-3-m02-evidence.md). Instalação e desinstalação físicas pendentes. |
| M03 | Fonte e benchmark local verificados | [Relatório](redesign-3-m03-evidence.md). Provedor real e testes em mais máquinas/modelos pendentes. |
| M04 | Diagnóstico de reconexão verificado e teste de saída em fonte | [Relatório](redesign-3-m04-evidence.md). Reconhecimento, saída audível e escolha de dispositivo por operação pendentes de homologação ou implementação. |
| M05 | Biblioteca, tarefas e guias em fonte | [Relatório](redesign-3-m05-evidence.md) e [matriz de 20 ferramentas](redesign-3-m05-matrix.md). Aceite visual e verificações no cliente pendentes. |
| M06 | Visão local, perguntas por texto e atas revisadas em fonte | [Relatório](redesign-3-m06-evidence.md). Uma inferência real com imagem fictícia passou. Captura, transcrição física e homologação completa continuam abertas. |
| M07 | Painel de privacidade, acessos em lote, guias e backup protegido | [Relatório](redesign-3-m07-evidence.md). Migração restante e validação de configurações continuam abertas. |
| M08 | Feedback e 50 guias PT-BR, EN e ES verificados em fonte e no Windows hospedado | [Relatório](redesign-3-m08-evidence.md). Localização das demais telas, validação de usabilidade e revisão pelo responsável pendentes. |
| M09 | Papéis, revogação, MFA e inventário de domínios do Worker verificados | [Relatório](redesign-3-m09-evidence.md). Segunda identidade, expiração e registros administrativos de acesso pendentes. |
| M10 | Tema escuro padrão, IA com chave própria e novos fluxos locais ativos na homologação privada | [Relatório](redesign-3-m10-evidence.md). Inferência em provedor real, ferramentas restantes e qualificação final pendentes. |
| M11 | Prévia institucional verificada em Chromium e axe | [Relatório](redesign-3-m11-evidence.md). A revisão humana e a promoção da prévia continuam em aberto. |
| M12 | Matriz de código-fonte e protocolo de qualificação registrados | [Cobertura das 50 ferramentas](redesign-3-m12-source-matrix.md) e [qualificação](redesign-3-m12-qualification.md). Homologação integrada, pontuação ≥90/100 baseada em evidências e autorização de publicação pendentes. |

As validações físicas e os acessos externos permanecem em aberto. Incrementos de código-fonte independentes podem avançar com esse registro, preservando o fluxo anterior e as barreiras de publicação. O branch continua em desenvolvimento. Nenhuma avaliação de 90/100 foi atribuída.

## Ponto de retomada

- Desktop em `b39ee36`. O [CI de regressão](https://github.com/Kgasil/aeris/actions/runs/46472214198) encontrou 671 testes, com 667 aprovações e quatro testes ignorados. Os workflows de shell e instalação também passaram nesse commit. As janelas verificadas depois do pedido de pausa no computador do responsável foram executadas somente nos runners hospedados.
- Prévia institucional em `eba6197`. [CI de fonte](https://github.com/Kgasil/aeris/actions/runs/46471946846) aprovado. A navegação automatizada da prévia ficou pendente porque a abertura do endereço local não foi autorizada pelo navegador.
- Retomar com a revisão funcional dos fluxos abertos do Desktop, a recuperação da cópia privada do protótipo e a homologação física de áudio, imagem e instalação. Provisionamento privado abre M09. Conclusão e lançamento continuam sujeitos ao aceite do candidato e à evidência do pacote exato.

## Retomada em 30/11/2026

- Em `c67fe09`, o Desktop passou em 684 testes de regressão, com quatro ignorados, e em 51 roteiros de interface. Os roteiros usam dados fictícios e substituições quando indicado, como áudio e OCR. As evidências cobrem a versão de código-fonte. [Regressão](https://github.com/Kgasil/aeris/actions/runs/46510341528) · [Fluxos](https://github.com/Kgasil/aeris/actions/runs/46510341562)
- O painel de privacidade ganhou um resumo dos dados e uma confirmação de revogação comum à tela de permissões. Os 50 guias estão acessíveis na biblioteca. Reuniões exporta uma ata revisada para o destino escolhido e Voz e áudio oferece um teste opt-in da saída padrão.
- A cópia aprovada do HTML ainda não foi localizada nas pastas pesquisadas ou no Google Drive acessível. A verificação física de microfone, saída e captura segue em aberto. O Windows cliente havia informado ausência de reconhecedores de fala nos três idiomas previstos.

## Checkpoint de visão local e dados revisados

- Em [50b8a84](https://github.com/Kgasil/aeris/commit/50b8a84ecd80044e88aeeef7b5034a33d898dd08), o cancelamento de visão interrompe a leitura local antes e depois dos cabeçalhos, a cópia de uma ata exige a confirmação da revisão vigente e o backup publica o nome final só depois de sincronizar o arquivo temporário. O relatório de M06 registra uma inferência de imagem fictícia medida em uma versão intermediária.
- A regressão hospedada no Windows encontrou 698 testes, com 694 aprovações e quatro ignorados. No Ubuntu, passaram 26 de 27 testes focais, com um caso específico de Windows ignorado. As janelas de teste deste checkpoint, após a solicitação do responsável, rodaram somente nos runners hospedados. [Regressão e verificação multiplataforma](https://github.com/Kgasil/aeris/actions/runs/46561857925)
- Os 51 roteiros do Desktop passaram no Windows hospedado com dados fictícios. O workflow de instalação M02 também passou. [Roteiros do Desktop](https://github.com/Kgasil/aeris/actions/runs/46561857918) · [Aceite de fonte M02](https://github.com/Kgasil/aeris/actions/runs/46561857859)

## Checkpoint da prévia institucional

- Em [c770eac](https://github.com/Kgasil/aeris/commit/c770eac4facb431d6ae9b3e5e421c51fa7126ceb), a prévia preserva o endereço de preparação de IA usado pela página pública de distribuição. O runner Ubuntu confirmou as nove combinações de idioma e tamanho de tela no Chromium, o atalho de foco, o feedback local e o endereço fixo da issue pública. [Workflow do site](https://github.com/Kgasil/aeris/actions/runs/46562397815)

## Checkpoint de guias e preferências

- Em [f1b4e76](https://github.com/Kgasil/aeris/commit/f1b4e7678c4eeb30a2d84d467451571143e705aa), a Biblioteca oferece os 50 guias nos três idiomas. A janela de Aparência preserva as mudanças independentes de favoritos. O [ensaio de compatibilidade](redesign-3-m07-evidence.md#preferências-e-perfil-anterior) registrou a leitura de um perfil fictício 2.0 e o procedimento de retorno para Checklist com prazos.
- O Windows hospedado aprovou 696 de 700 testes, com quatro ignorados, e os 51 roteiros do Desktop. O Ubuntu aprovou 26 de 27 testes focais, com um ignorado. O workflow de instalação também passou e gerou uma captura do guia de Checklist. [Regressão](https://github.com/Kgasil/aeris/actions/runs/46562947119) · [Roteiros](https://github.com/Kgasil/aeris/actions/runs/46562946983) · [Captura](https://github.com/Kgasil/aeris/actions/runs/46562947009/artifacts/15446806641)

## Checkpoint de 01/12/2026

- Site em `c7bfd2e`. O Chromium confirmou melhorias no feedback, inclusive com cores forçadas. O axe concluiu a auditoria de dez estados com zero violações e uma regra para revisão. A verificação complementar cobriu contraste nas duas capturas PT-BR. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46634257649)
- Desktop em `8a819f7`. Passaram 702 de 706 testes no Windows e 51 de 51 roteiros, com quatro ignorados na regressão. O Ubuntu aprovou 26 de 27 casos. O diagnóstico mostra os padrões de uso geral e chamadas. O verificador de distribuição exige os SHA-256 do Defender para o instalador e o ZIP, e a confirmação explícita da integridade após a varredura. [Regressão](https://github.com/Kgasil/aeris/actions/runs/46634642310) · [Roteiros](https://github.com/Kgasil/aeris/actions/runs/46634642411)
- A base Web local passou em 11 testes com identidades fictícias e ganhou um estudo de escopo dos 50 fluxos. A cópia do HTML aprovado segue pendente após conferir o artefato original de M01. [Web privada](redesign-3-m09-evidence.md) · [Referência visual](redesign-3-m01-evidence.md#recuperação-da-referência-visual)
- O ensaio WebView2 em `2fe5cb1` passou em três perfis novos. O teste observou uma ação nativa restrita, bloqueio de navegação e foco no DOM. A primeira resposta levou 10,89 s, e as seguintes 1,93 s e 1,91 s no mesmo runner. O ensaio se limita a uma página sintética. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46635284639)
- Em `5e72b3d`, o Ubuntu aprovou nove casos sem exclusões, incluindo OCR com Tesseract real nos três idiomas e os três testes de segurança dependentes de outro sistema que ficaram de fora no Windows. Esse ensaio usa imagens fictícias e o código-fonte. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46635630407)

## Checkpoint do autoteste e do repositório privado

- Em `ab86220`, passou o autoteste do Redesign pelo ponto de entrada do Desktop em perfil temporário. A regressão hospedada aprovou 705 de 709 casos, com quatro ignorados, e os 51 roteiros passaram. A homologação do executável empacotado depende da autorização e do candidato exato. [Regressão](https://github.com/Kgasil/aeris/actions/runs/46638396428) · [Roteiros](https://github.com/Kgasil/aeris/actions/runs/46638396457)
- O repositório privado dedicado recebeu a fonte validada em branch de desenvolvimento. Os 11 testes de acesso passaram no código e no módulo preparado pelo Wrangler em modo de simulação. A conta de hospedagem e o provedor de identidade continuam pendentes. [Relatório M09](redesign-3-m09-evidence.md)

## Checkpoint de 02/12/2026

- O HTML fornecido pelo responsável coincide com o hash do roadmap. A primeira revisão da tela inicial passou em 707 de 711 testes do Windows remoto, com quatro ignorados, e nos 51 roteiros de interface. [Relatório M01](redesign-3-m01-evidence.md#primeira-revisão-da-tela-inicial)
- A base do Aeris Web foi carregada no Worker de homologação após a autorização do responsável. A API confirmou `workers.dev` e prévias desativados. A configuração de Access precede a abertura da rota. [Relatório M09](redesign-3-m09-evidence.md)
- Após aplicar o Access e vincular a audiência, a rota HTTPS de homologação passou a exigir login. As quatro rotas verificadas sem cookies responderam com redirecionamento ao Access. A lista de papéis do Aeris ainda está vazia e as prévias continuam desativadas. [Relatório M09](redesign-3-m09-evidence.md#homologação-com-cloudflare-access)
- Após cadastrar o responsável, a sessão autenticada abriu a página privada e a API administrativa. A verificação anônima das quatro rotas continuou a exigir login. [Relatório M09](redesign-3-m09-evidence.md#homologação-com-cloudflare-access)
- A sessão de homologação confirmou o bloqueio da área administrativa para membro e o bloqueio da página inicial e da API de sessão após remover o papel. O papel administrativo foi restaurado. A fonte e o pacote de simulação passaram nos 11 casos de autorização no CI privado. [Relatório M09](redesign-3-m09-evidence.md#papéis-e-regressão-da-homologação-em-02122026)
- O menu do Desktop segue os dois grupos e as 13 entradas aprovadas. O Windows hospedado verificou o foco e a rolagem do menu, a Central de ajuda e o feedback local. Passaram 709 de 713 testes de regressão, com quatro ignorados, e 51 roteiros de interface. [Relatório M01](redesign-3-m01-evidence.md#navegação-e-central-de-ajuda)

## Checkpoint de 04/12/2026

- A homologação Web inicia em tema escuro e oferece a opção clara na barra superior e em Aparência. A Biblioteca liga 30 operações e seis áreas de trabalho aos seus cartões, com os 50 IDs preservados. Privacidade explica as permissões vigentes e limpa os dados da aba após confirmação. [Relatório M10](redesign-3-m10-evidence.md#tema-escuro-e-novas-ferramentas-locais)
- A revisão de Expansão, E-mail e Análise de links passou nos 18 testes de fonte e pacote, nos dois roteiros Chromium e em dez estados automatizados com axe. Após ativar, os seis pedidos sem sessão continuaram a exigir login. A amostra automatizada de conversas usa provedores simulados. [Relatório M10](redesign-3-m10-evidence.md#expansão-de-texto-rascunhos-de-e-mail-e-análise-de-links)
- A etapa de Painéis e Relatórios passou em 21 testes de fonte, 18 testes do pacote e dois roteiros Chromium, incluindo o download verificável em TXT. Os seis pedidos sem sessão foram redirecionados ao Access. [Relatório M10](redesign-3-m10-evidence.md#painéis-e-relatórios-de-csv)
- A etapa de Plano de estudos, Pesquisa e Treino de entrevista passou em 21 testes de fonte, 18 testes do pacote, dois roteiros Chromium e 15 estados com axe. [Relatório M10](redesign-3-m10-evidence.md#trilhas-referências-e-prática-de-entrevista)
- A etapa de Voz e áudio, Pronúncia e Leitura acessível passou com vozes simuladas. O teste de saída audível no dispositivo permanece aberto. [Relatório M10](redesign-3-m10-evidence.md#voz-local-e-leitura-acessível)
- A etapa de Reuniões, Prateleira temporária e Metadados passou em 21 testes de fonte, 18 testes do pacote, dois roteiros Chromium e 21 estados com axe. [Relatório M10](redesign-3-m10-evidence.md#atas-de-reunião-e-ferramentas-de-arquivos)
- A etapa de Lembretes, Favoritos de links e Documentos passou nos dois roteiros Chromium e em 24 estados axe, incluindo verificação de prazo simulado e leitura de texto UTF-8. [Relatório M10](redesign-3-m10-evidence.md#lembretes-favoritos-de-links-e-documentos)
- A etapa de tradução, comandos e seleção explícita de contexto passou em 21 testes de fonte, 18 no pacote, dois roteiros Chromium e 27 estados axe. [Relatório M10](redesign-3-m10-evidence.md#rascunhos-de-tradução-comandos-e-contexto)

## Checkpoint de 05/12/2026

- A Biblioteca liga 33 operações e seis áreas de trabalho aos respectivos cartões. Espaço de trabalho, Linha do tempo e Busca passaram em 21 testes de fonte, 18 no pacote, dois roteiros Chromium e 30 estados com axe. Os seis pedidos sem sessão continuaram a exigir login. [Relatório M10](redesign-3-m10-evidence.md#espaços-de-trabalho-linha-do-tempo-e-busca)
- A revisão ativa cobre os 50 cartões com 37 ferramentas em diálogos, seis destinos Web e sete orientações de uso no Desktop. Passaram 21 testes de fonte, 18 do bundle, dois roteiros Chromium e 34 estados com axe. [Relatório M10](redesign-3-m10-evidence.md#catálogo-de-50-ferramentas-e-fluxos-de-texto)
- O Windows hospedado verificou as amostras de tema do Desktop e a aplicação explícita da preferência. A prévia institucional em três idiomas já descreve corretamente a homologação privada. [Desktop](redesign-3-m01-evidence.md#prévia-dos-temas-em-aparência) · [Prévia institucional](redesign-3-m11-evidence.md#estado-público-descrito-na-prévia)
