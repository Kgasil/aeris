# Preparação para M11 — site institucional

Estado em 30/11/2026: prévia estática em `site/institutional/` na branch de desenvolvimento. O site GitHub Pages ativo continua nas páginas publicadas de `main`. A aplicação Web privada planejada para M09–M10 exige infraestrutura à parte.

## Evidências

- Fonte publicada de referência em [main b460bbf](https://github.com/Kgasil/aeris/tree/b460bbf42ad2e061394a4ce471a89149216b4b95). As páginas institucional, espanhola, Web Lab, status e prévia da extensão retornaram HTTP 200 no inventário. A prévia mantém o símbolo oficial do Aeris como recurso local e os seis destinos do ecossistema GRAAL.
- Seções em PT-BR, EN e ES para Desktop, disponibilidade, instalação, modelos, roadmap e suporte. Links preservados para Web Lab, condições de distribuição, extensão, política de segurança e código. Os pontos `#inicio`, `#produto`, `#ferramentas`, `#principios`, `#instalacao`, `#desktop-history` e `#roadmap` estão presentes na prévia.
- O formulário de relato só prepara texto no navegador. A prévia mostra o conteúdo literal, invalida a revisão após edição e exige clique para copiar. O link para a issue pública não contém o rascunho. A política de conteúdo impede formulários remotos e conexões em segundo plano.
- Na primeira rodada, a validação de fonte verificou IDs únicos, âncoras internas, rótulos, três idiomas, recursos locais e política de conteúdo. O teste da lógica JavaScript com DOM simulado verificou troca de idioma, revisão, cópia explícita e descarte de prévia. A autorização impediu a execução no navegador local. A rodada hospedada de Chromium está registrada abaixo.
- GitHub Actions confirmou a árvore exata de [eba6197](https://github.com/Kgasil/aeris/commit/eba6197799b42b442bc066cec764be83b8938f28). O job verificou 27 IDs, 74 chaves de interface, três idiomas e os fluxos JavaScript simulados. [Workflow de fonte](https://github.com/Kgasil/aeris/actions/runs/46471946846)

## Endereços públicos e compatibilidade da prévia

Em 30/11/2026, a consulta HTTP retornou 200 nos sete endereços abaixo. A prévia mantém as âncoras institucionais usadas nas subpáginas. O estado da distribuição aponta para `index.html#aeris-ai-setup`, que passa a levar à orientação de instalação e IA opcional. Os detalhes históricos de integridade e distribuição continuam nas páginas atuais.

| Endereço atual | Correspondência na prévia ou ação em uma eventual promoção |
| --- | --- |
| [`/`](https://kgasil.github.io/aeris/) e [`index.html`](https://kgasil.github.io/aeris/index.html) | A prévia tem equivalente institucional e preserva `#inicio`, `#produto`, `#ferramentas`, `#principios`, `#instalacao`, `#aeris-ai-setup`, `#desktop-history` e `#roadmap`. Manter as duas entradas para a página inicial. |
| [`es.html`](https://kgasil.github.io/aeris/es.html) | Manter o caminho público e conferir a ligação para `index.html?lang=es`. A prévia interpreta `?lang=es` e `?lang=en`. |
| [`demo.html`](https://kgasil.github.io/aeris/demo.html) | Manter as demonstrações. A prévia tem link para o Web Lab e o retorno à instalação usa `index.html#instalacao`. |
| [`release-status.html`](https://kgasil.github.io/aeris/release-status.html) | Manter status, condições de uso e evidências históricas. A prévia encaminha o visitante para esta página, e o retorno à instalação de IA usa `index.html#aeris-ai-setup`. |
| [`extension-preview.html`](https://kgasil.github.io/aeris/extension-preview.html) | Manter a página da extensão e o retorno a `index.html#instalacao`. A prévia liga para esta página na seção de disponibilidade. |
| [`extension-validation.html`](https://kgasil.github.io/aeris/extension-validation.html) | Manter a página de validação e o acesso a partir da página da extensão. |

Antes da promoção, conferir os fragmentos históricos adicionais que apontavam para versões e botões experimentais, os caminhos de `downloads/` e os links para releases. O inventário confirmou as páginas HTML por HTTP e analisou os links presentes nas respostas.

## Validação renderizada

- Chromium 159.0.8154.6 conferiu o código de [c770eac](https://github.com/Kgasil/aeris/commit/c770eac4facb431d6ae9b3e5e421c51fa7126ceb) no runner Ubuntu. A matriz passou em PT-BR, EN e ES nas áreas de 1440 × 900, 768 × 1024 e 320 × 780. O teste mediu a largura, verificou o título e o foco visível no atalho de conteúdo e abriu o retorno histórico para a seção de instalação em inglês. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46562397815)
- O fluxo de feedback verificou estado vazio, conteúdo literal, foco na prévia, cópia explícita, invalidação após edição e ausência de dados em cookies, armazenamento local e armazenamento de sessão. O teste interceptou o endereço da issue pública e confirmou que a requisição planejada era GET para a URL fixa sem texto nem referenciador. Nenhum relato foi enviado. [Capturas de desktop e celular em PT-BR](https://github.com/Kgasil/aeris/actions/runs/46562397815/artifacts/15446601152)
- A conferência de fonte passou com 28 IDs, 74 chaves de interface e três idiomas. A revisão humana de contraste, leitor de tela, texto público e promoção segue aberta.

## Acessibilidade do feedback

- Em [c7bfd2e](https://github.com/Kgasil/aeris/commit/c7bfd2e9d43649024624c52d830ff4f273e51702), o status do formulário permanece disponível à tecnologia assistiva, a prévia tem região nomeada e o seletor preserva o indicador nativo em cores forçadas. O teste em Chromium confirmou foco, revisão e o controle em alto contraste. O axe-core 4.14.0 registrou 31 regras aprovadas, zero violações e uma regra de contraste para revisão em cada um dos dez estados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46634257649) · [Relatórios e capturas](https://github.com/Kgasil/aeris/actions/runs/46634257649/artifacts/15480282488)
- Os relatórios sinalizaram os mesmos sete elementos para revisão de contraste. A inspeção das capturas PT-BR de desktop e celular e o cálculo conservador de luminância encontraram mínimo de 4,99:1 no texto do selo e 4,91:1 no título. O texto do seletor chegou a 14,10:1 e sua borda interna a 3,16:1. O exame abrange as duas capturas em português. A revisão dos demais enquadramentos e idiomas e o percurso em leitor de tela continuam abertos. [Contraste de texto](https://www.w3.org/WAI/WCAG22/Techniques/general/G18) · [Contraste de texto grande](https://www.w3.org/WAI/WCAG22/Techniques/general/G145)

## Estado público descrito na prévia

- A revisão `914d4b6f5d5c5e20fcf8b408bacafddb1ef515df` distingue as demonstrações públicas do Web Lab da homologação privada do Aeris Web. As descrições em PT-BR, inglês e espanhol informam que tarefas, notas e IA opcional com chave própria fazem parte da prévia privada.
- Os testes estáticos verificaram 28 IDs, 74 chaves de interface e ausência de endereços do serviço privado. As verificações de interação e as amostras renderizadas com Chromium e axe passaram. [Workflow](https://github.com/Kgasil/aeris/actions/runs/47471822763)

## Próximas validações e reversão

Antes de promover a prévia, revisar as capturas de celular e desktop, completar o percurso assistivo com leitor de tela, auditar redirecionamentos e links antigos de distribuição e aprovar o texto público. Qualquer link de login depende do serviço privado autenticado aprovado.

Para reverter a prévia, reverter apenas o commit da preparação institucional. Não há etapa de deploy ou alteração de configuração de GitHub Pages neste incremento.
