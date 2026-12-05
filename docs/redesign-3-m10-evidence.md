# M10 — Interface privada do Aeris Web

Em 03/12/2026, o responsável autorizou iniciar a interface Web pelo HTML aprovado. A referência local conferida tem SHA-256 `c943bfd7eae723784207cf04cb8532666f70f7a2add3602499c65da936525c20`. O código e as imagens de teste da aplicação ficam no repositório privado autorizado.

## Início e biblioteca

- A versão compilada reproduz a paleta nas duas aparências, os dois grupos do menu e os pontos de quebra do protótipo. Início e Biblioteca estão navegáveis, com busca, filtros, favoritos temporários e detalhes para as 50 ferramentas organizadas em 10 categorias. Os controles de funcionalidades que ainda estão em desenvolvimento aparecem indisponíveis. Os avisos de homologação identificam a versão privada.
- No CI privado, os 11 casos de autorização passaram na fonte e no pacote. O Chromium cobriu as larguras 1366, 901, 900, 581, 580 e 360 px, a rolagem horizontal, o centramento do editor, o modo recolhido, os dois temas, busca, favoritos, diálogos e o atalho de teclado para o conteúdo. O ensaio também confirmou ausência de erros de página, requisições externas e armazenamento Web pela interface. As capturas de 1366 × 820 e 360 × 820 vêm desse ensaio com identidade fictícia.
- O módulo compilado local teve o mesmo SHA-256 do CI privado, `c1026b1388531c799bc651a795ce800f299c6bd2a2e433e8ddc90372c1c3d47c`. A revisão foi ativada no Worker de homologação com os bindings de origem, audiência e papéis verificados. A sessão com MFA abriu o Início e a Biblioteca e exibiu 50 cartões. Cinco GETs sem cookies, cobrindo HTML, CSS, JavaScript e as APIs de sessão e administração, retornaram HTTP 302 para o Access.
- Continuam abertas a integração das outras telas e a execução das ferramentas, além da comparação visual completa do protótipo nos navegadores-alvo. As pendências de identidade adicional, expiração e logs de acesso estão registradas em [M09](redesign-3-m09-evidence.md).

## Anotações e Tarefas

- Anotações permite criar, reabrir e editar notas. Uma nota pode preencher o campo de Tarefas para revisão antes de adicionar. Tarefas permite adicionar, concluir, reabrir e excluir itens, com contadores atualizados. Notas, rascunhos e tarefas são mantidos em memória enquanto a aba estiver aberta.
- O CI privado confirmou navegação por teclado, limites dos campos, exibição literal de texto parecido com HTML, revisão antes de adicionar e descarte de dados após recarregar. Os 11 testes de autorização voltaram a passar na fonte e no pacote. O pacote de simulação local e o do CI coincidiram com SHA-256 `501a5a4cb3b45865fad35cbb857456d8083c860b61a563f11e18ed2d721af83c`.
- Com a sessão autorizada, as duas telas abriram no Worker privado após a implantação da revisão. Os bindings existentes de origem, audiência e papéis foram conferidos antes da ativação.

## Conversar com chave própria de IA

- Configurações aceita uma chave criada pelo usuário e oferece links oficiais dos dois provedores. O **?** abre a Central de ajuda com instruções, limites e critérios para escolher. A recomendação é Groq em projeto Free, com GPT OSS 20B fixo. OpenRouter Free escolhe entre modelos gratuitos. A conversa exige o envio explícito de texto e informa qual provedor o receberá. [Groq](https://console.groq.com/docs/rate-limits) · [OpenRouter](https://openrouter.ai/openrouter/free)
- A chave fica em memória da aba e segue por HTTPS no envio autorizado. A revisão corrigiu o parâmetro de resposta da Groq e rejeitou chaves cujo formato pertence ao provedor diferente. A troca de provedor apaga o histórico e os rascunhos de IA. O Worker revalida a origem, a sessão, o papel e o formato da requisição. Limita tamanho e prazo e usa destinos e modelos fixos.
- No CI privado, 18 testes passaram na fonte e no pacote. Os dois roteiros Chromium cobriram a interface e as conversas com provedores simulados, incluindo troca de chave, texto literal, ausência de armazenamento e uso do teclado. Quatro estados de Conversar, Configurações e Ajuda passaram na auditoria automatizada WCAG com axe. O pacote local e o do CI coincidiram com SHA-256 `cc82492480e7fc9c577991ffe1ea63245c19c5aa23fd6c15d326071d9518786a`.
- Após a ativação na homologação privada, a sessão autorizada abriu o guia, Configurações e Conversar. Os cinco GETs e o POST de conversa sem sessão foram redirecionados pelo Access. O envio com uma chave válida de plano gratuito ainda precisa ser demonstrado no serviço de cada provedor, e as demais categorias da rubrica continuam em avaliação. Nenhuma nota de aceite foi atribuída.

## Primeiras ferramentas locais

- A biblioteca abre Conversor, Revisão de texto e Comparar arquivos para textos colados. O Conversor aceita comprimento, massa e temperatura. A Revisão permite contar e normalizar texto enquanto preserva o original. A comparação mostra linhas originais e revisadas lado a lado. O navegador processa a entrada e limpa os campos ao fechar cada ferramenta.
- O Chromium verificou navegação por teclado, decimal com vírgula, validação de temperatura, conservação do texto original, resultado por linha e limpeza dos campos. Na sessão autorizada, a biblioteca exibiu 50 cartões, converteu 2,5 m em 250 cm e abriu as duas ferramentas de texto.

## Ajustes visuais no Início e em Tarefas

- A conferência local encontrou os 12 valores da paleta do HTML aprovado na versão Web, tanto no tema claro quanto no escuro. Tarefas recuperou a altura de linha do protótipo nos contadores e passou a usar números de largura uniforme. O estado vazio indica como adicionar o primeiro item.
- O Início voltou a permitir redimensionar o campo de texto. O indicador verde mostra o modelo configurado ou abre Configurações para incluir a chave. Na homologação, um rascunho fictício foi transferido à conversa sem envio ao provedor.
- No CI privado, os 18 testes passaram na fonte e no pacote e os dois roteiros Chromium passaram, incluindo os controles novos e a auditoria acessível da IA. O SHA-256 `b79b2620f0865eb225fde6867a01bea0769a301f3cf3070e0ba347c107871e82` coincidiu entre o pacote local e o do CI. A revisão foi verificada na sessão autorizada. Seis requisições anônimas foram redirecionadas ao Access. As capturas mostram Tarefas em tema claro a 1000 × 820 e Início em tema escuro a 1366 × 820.

## Tema escuro e novas ferramentas locais

- Em 04/12/2026, o Aeris Web passou a expor **Escuro (padrão)** e **Claro** em Configurações → Aparência. A escolha acompanha a aba enquanto a página está aberta. Os 12 valores da paleta de cada tema conferem com o HTML aprovado. O contraste da navegação clara expandida e do contorno dos campos foi ajustado para os componentes em uso.
- A Biblioteca manteve os 50 IDs e abriu oito operações locais adicionais: Concentração (06), Ideias (14), Textos rápidos (18), Cartões de revisão (28), Análise de dados (36), Calculadora (39), Matriz de decisão (40) e Verificar integridade (48). Os cartões 08, 12, 46 e 49 abrem as áreas de Tarefas, Anotações, Privacidade e Permissões. A análise processa CSV colado e a verificação lê o arquivo escolhido só ao calcular SHA-256.
- O Chromium verificou os oito fluxos, os dados da aba, a confirmação de limpeza, os seletores de tema e a preservação de dois rascunhos. O primeiro ensaio expôs o comportamento nativo da tecla Esc no campo de busca. O segundo detectou contraste insuficiente de rótulos no menu claro expandido. A revisão `c27dbb141d2444ac51a9f5a1eb52f7c7c8e15f80` aprovou os dois roteiros, os sete estados axe com regras WCAG A e AA e os 18 testes tanto na fonte quanto no bundle.
- O pacote local e o do CI privado coincidiram no SHA-256 `24c721b520d1382bdba95e3d4dbfc2021535aa1fe984fa20fce32e688698d258`. A versão foi ativada no Worker de homologação com os três bindings conferidos. Os cinco GETs e o POST de conversa sem sessão retornaram HTTP 302 para o Access. As capturas de Início, Tarefas e CSV foram produzidas no CI com dados fictícios.

## Expansão de texto, rascunhos de e-mail e análise de links

- A Biblioteca abriu Expandir texto (19) com regras locais na aba, E-mail (24) com rascunhos em três idiomas e Análise de links (47) com inspeção estrutural. A análise é feita no navegador e a saída omite credenciais, caminho e conteúdo da consulta. Os rascunhos podem ser copiados manualmente. A amostra de paridade conferiu 26 rascunhos Web com a função usada no Desktop.
- O primeiro teste Chromium da revisão confundiu o texto explicativo com um valor fictício da URL. Com valores de teste inequívocos, os dois roteiros e os dez estados axe passaram. Os 18 testes de acesso e conversa passaram na fonte e no bundle.
- A revisão `0109954ccb707f678e20611915e9d001832e1ede` foi ativada na homologação depois de confirmar o SHA-256 `f3b0163d010ae48b1c0fbb497c2c84de3a0a438e2bd74deefc2f4f87c884ad51` no CI e no pacote local. Cinco GETs e o POST de conversa sem sessão retornaram HTTP 302 para o Access após a ativação.
- O teste da primeira resposta de IA usando um projeto Free real continua registrado na qualificação.

## Painéis e relatórios de CSV

- Os IDs 36, 37 e 38 compartilham a validação de CSV. Painéis organiza contagem, soma ou média por categoria e conserva o sinal dos resultados. Relatórios descreve colunas, células ausentes e duplicatas, com prévia e download explícito em TXT. A agregação está no painel.
- A primeira compilação introduziu uma dependência interna do empacotador no módulo do navegador. O CI identificou a falha no fluxo anterior de Análise de dados. A revisão `b645c4428d47bb065305c92fc4b0c585e3e7c931` aprovou 21 testes de fonte, 18 do pacote e os dois roteiros Chromium. Os testes verificaram o arquivo baixado, a substituição de dados, valores positivos e negativos e os limites do analisador.
- A homologação recebeu a revisão depois de confirmar o SHA-256 `2c9f98f33cf35784716450a76754b0ce086a72c11763b6c66af5306d0943c61b`. Cinco GETs e o POST de conversa sem sessão foram redirecionados ao Access. A captura do painel vem do CI com dados fictícios.

## Trilhas, referências e prática de entrevista

- Plano de estudos (26) cria trilhas com assuntos, estimativas, ordenação e progresso. Pesquisa (27) reúne referências informadas na aba, com busca, estado e uma prévia descritiva dos campos. Treino de entrevista (33) contém 12 perguntas em quatro áreas e guarda respostas e autoavaliação na aba.
- A revisão `3100e1af1870a6ea10c912904b9ade75e0ba1aeb` aprovou 21 testes de fonte, 18 no pacote, os dois roteiros Chromium e 15 estados com axe. Os roteiros verificaram pesquisa com acentos, referências como texto, reorganização e conclusão de assuntos e recuperação de respostas por pergunta.
- O módulo ativo teve SHA-256 `d7b3e35145ebe54e118c0649cbe70aded52a90e2753be2958ab2a17996c3e2d7` no CI e no pacote local. Os cinco GETs e o POST de conversa sem sessão retornaram HTTP 302 para o Access.

## Voz local e leitura acessível

- A revisão `c5532f7f46f6f61e549caf84657325aba37d6c8b` habilitou Voz e áudio, Leitura em voz alta (22), Pronúncia (29) e Leitura acessível (30). A reprodução exige a ação Ouvir e uma voz identificada pelo navegador como local no idioma selecionado. Quando só há vozes remotas, a reprodução permanece indisponível.
- O Chromium usou vozes fictícias para verificar seleção local, rejeição de vozes remotas, repetições, interrupção e estado sem voz. A leitura acessível foi testada com texto literal, tamanho, alto contraste e guia de linha. Passaram 21 testes de fonte, 18 testes do pacote, dois roteiros Chromium e 18 estados axe. A saída audível no dispositivo continua em aberto. [Especificação de voz](https://wicg.github.io/speech-api/#dom-speechsynthesisvoice-localservice)
- Os pacotes local e do CI tiveram SHA-256 `ffc121a64b58e0f3b2ea21ec9f81ac8ebbda2536fa99ec40174b82b7bbbafcd7`. A revisão foi ativada na homologação e os seis pedidos anônimos foram redirecionados ao Access.

## Atas de reunião e ferramentas de arquivos

- Reuniões (25) abre pela navegação, pelo Início e pela Biblioteca. A aba guarda a pauta, decisões e ações. A confirmação de revisão vale para a prévia vigente da ata. As ações podem preencher o campo de Tarefas para revisão.
- A prateleira (43) guarda informações sobre arquivos. Metadados (50) lê até 256 KiB do cabeçalho para obter dimensões de PNG, GIF ou JPEG, além dos campos informados pelo navegador.
- A revisão `01c6b0a4f26c3e3169c0dd3644c9132d80a3f21c` aprovou 21 testes de fonte, 18 do pacote, dois roteiros Chromium e 21 estados axe. Os testes cobriram prévia e exportação em TXT, invalidação da revisão após editar, preservação de rascunho, tarefa sem criação automática, prateleira e cabeçalho PNG.
- O SHA-256 `d264e5276b7c3ff9a52895da3d63bc783795a0be35977b19b577f2aaba46f74e` coincidiu entre o pacote local e o do CI. Após a ativação na homologação, os seis pedidos sem sessão foram redirecionados ao Access.

## Lembretes, favoritos de links e documentos

- Lembretes (09) verifica prazos durante a sessão e mostra o aviso dentro da página. Favoritos de links (15) valida o endereço e mostra uma prévia antes de habilitar o link. Documentos (41) lê texto UTF-8 de até 256 KiB no navegador.
- Na revisão `e52ac45713d7f9690697eeb65075006259563bbd`, o Chromium verificou a chegada de um lembrete com relógio simulado, rejeição de credenciais em URL, prévia sem navegação, texto literal e rejeição de UTF-8 inválido. Passaram 21 testes de fonte, 18 testes do pacote, dois roteiros Chromium e 24 estados axe.
- O SHA-256 `224445ebd27557771b2834fa129d56566358d3760253dc0d12891086eda685c8` coincidiu entre o CI e o pacote local. A revisão está ativa na homologação, com seis pedidos sem sessão redirecionados ao Access.

## Rascunhos de tradução, comandos e contexto

- Tradução (21) monta um pedido no idioma escolhido para revisão em Conversar. Contexto (32) inclui somente as notas e tarefas explicitamente selecionadas. O envio usa o provedor configurado na conversa. Assistente de comandos (31) abre uma proposta de tarefa ou anotação para aprovação.
- A revisão `1986fc6574903729b4607bdae61cbc0663eb84a5` aprovou 21 testes de fonte, 18 testes do pacote, dois roteiros Chromium e 27 estados axe. O Chromium verificou que a tradução preserva o rascunho preexistente, a proposta de tarefa permanece em edição e os registros não selecionados ficam fora da mensagem.
- O SHA-256 `67d6d26be43cfe5747ba1b19fa219ef1324d0b5ca99f24eb6688a4beb193eab0` coincidiu com o pacote do CI. A versão está ativa na homologação, com seis pedidos sem sessão redirecionados ao Access. A inferência da tradução no projeto Free real continua em aberto.

## Espaços de trabalho, linha do tempo e busca

- Espaço de trabalho (07) guarda grupos de atalhos para as ferramentas abertas na Web. Linha do tempo (13) mostra ações da sessão em notas e tarefas. Busca (34) abre diretamente notas, tarefas ou ferramentas encontradas.
- Na revisão `b4e3240dd750c3e1b204100a1ba979ee8392a79f`, o Chromium verificou abertura da calculadora a partir de um espaço, eventos com horário e busca de uma nota pelo conteúdo. Passaram 21 testes de fonte, 18 testes do pacote, dois roteiros Chromium e 30 estados axe.
- O pacote ativo coincide com o SHA-256 `41995b7c24eac43a64b7cdbcce7fe3d78d693fb43472663def759c164c1d768a` do CI. As seis rotas sem sessão foram redirecionadas ao Access.

## Catálogo de 50 ferramentas e fluxos de texto

- Fluxos de trabalho (05) e Rotinas (10) reutilizam as regras de expansão e ajuste de espaços já abertas na Web. Área de transferência (17) guarda trechos colados voluntariamente. Revisão de código (35) oferece verificações textuais para Python. A validação sintática completa segue no Desktop.
- A revisão `f4858d7556bd43a1deba3d94a6ed83afbbe37a70` verificou os 50 cartões, sendo 37 ferramentas com diálogos Web, seis cartões com destinos Web e sete dependentes de recursos nativos. Os testes conferiram a recuperação de um trecho, os avisos por linha e a proposta de nota sem salvar automaticamente. Passaram 21 testes de fonte, 18 no pacote, dois roteiros Chromium e 34 estados axe.
- O módulo ativo coincide com o SHA-256 `c9b232f399b4be371298edd44f04b3b63d631902169c603acb5c9f8ab5d5e668` do CI. Após a ativação, os cinco GETs e o POST anônimos retornaram HTTP 302 para o Access.

## Qualificação da Web

| Critério do roadmap | Evidência disponível | Pendente para o aceite |
| --- | --- | --- |
| Funcionalidade e 50 ferramentas | 43 entradas Web e sete orientações para Desktop no catálogo, com os 50 IDs preservados. Roteiros cobrindo as ferramentas e os principais percursos. | Verificar a paridade integral de recursos nativos, os guias por ferramenta e o encaminhamento público para Desktop. |
| IA, voz e desempenho | Conversa com dois provedores simulados, retorno de erros e prazo da solicitação verificados. | Medir inferência em planos Free reais e verificar voz, captura e tempos no navegador do responsável. |
| UX e acessibilidade | Paletas, menu e pontos de quebra verificados. Trinta e quatro estados passaram no axe com regras WCAG A e AA. | Comparar as demais telas com a referência e validar leitor de tela e navegadores adicionais. |
| Privacidade e segurança | MFA, origem protegida, revogação, chave em memória e limites de requisição verificados. | Verificar expiração natural, segunda identidade e política de registros do Access. |
| Distribuição e confiabilidade | Pacote local conferido pelo SHA-256 do CI e ativado no Worker de homologação. | Qualificar o candidato final e exercitar a recuperação do serviço. |
| Ajuda, localização e suporte | Guia de APIs em português com links oficiais, requisitos de conta e cotas. | Verificar demais guias, idiomas e fluxo de suporte da Web. |

A nota deve usar a [rubrica do roadmap](redesign-3-roadmap.md#proposed-quality-rubric-not-an-achieved-score) sobre o candidato exato, com evidências para cada critério e o aceite do responsável.
