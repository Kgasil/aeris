# M01 — Native shell and shared design tokens / evidence (2026-11-30)

Status: source implementation and focused hosted tests passed; visual/client acceptance and native WebView bridge validation remain open. Not production release approval.

## Evidence
- Baseline roadmap 43b85c7e686; approved local prototype SHA-256 c943bfd7eae723784207cf04cb8532666f70f7a2add3602499c65da936525c20 independently confirmed. Original HTML remains outside public repository.
- Native shell commits e1edf8036c95f412c29e2ec1feab81268c99058d, aa3d358363baea70530178f08f36e3414a1ddefb, 1feab4a2d08c414777250a9b14428eee05f128f7. Test commit 527cfb04064b1cb2e6a925113664a4a75691695c. Workflow e7d59db4cf5165e355880fa4ee0aae34f90b4485.
- [Run 46450472096](https://github.com/Kgasil/aeris/actions/runs/46450472096), artifact 15394550794 ZIP SHA-256 f51c497d6eb5349e55c393cfbacc0a90c6062b4da63e47af0b1311054dec1fae, independently downloaded and CRC checked. 6 focused shell tests + 22 existing Experience tests passed. Native source screenshots included (dark/light, collapsed, compact, legacy catalog). Two screenshots at requested 1200x760 exceed hosted physical display, so not evidence of all controls fitting. Compact capture fits display and scrolls. No packaged or physical client test.
- Native measured initial source root startup 455.07 ms in this hosted run; content width expanded 790 px, collapsed 954 px (derived by 164 px sidebar difference and verified >100 px increase), native sidebar 238/74 px. Not end-user AI latency or comparable cross-engine benchmark.
- Local HTML concept rendered in Chromium 144.0.7559.96 using supplied HTML in an isolated page: 50 simulated tool routes reached, 238/74 px collapse, theme toggle, responsive width 900, no JS errors or HTTP(S) requests observed; page content navigation 110.6 ms excluding browser launch. Initial file URL was blocked by environment policy; used ordinary in-memory rendering. No backend or authentication validated.

## Architecture decision (provisional)
Use native Tk/ttk outer shell as current functional baseline because existing ExperienceHub owns permissions, tool dispatch, lifecycle and 50-tool registry. Introduce semantic tokens directly mapped from approved design; reuse design conventions in separate private Web implementation. Source review: `python desktop/main.py --redesign-3` (normal lock and terms checks retained); without flag existing interface remains default. Native rail actually collapses, home draft transfers to existing conversation without sending, six tile routes invoke existing services/views. No new model, speech, capture, provider, installer or web infrastructure functionality yet. Legacy catalog is intentionally unchanged until M05; 50-tool registry preserved, not all 50 operations revalidated.

Browser concept offers rounded cards and adaptive layout; native shell still has rectangular controls and does not yet reach full visual fidelity. Windows runner detected WebView2 runtime 131.0.2903.86, but runtime presence does not prove wrapper compatibility, sandboxed host bridge, licensing, memory, startup or installer integration. No native web bridge or new dependencies installed. Do not choose framework migration solely from browser demo timings. Future isolated bridge spike must measure cold startup, process memory, keyboard/accessibility, native dispatch, explicit origin/session allowlist, no arbitrary commands/loopback exposure, offline/rollback and redistribution obligations. Do not expose the private Web in public repo. Compare real screenshots with approved reference before replacing default interface.

## Recuperação da referência visual

Em 01/12/2026, o inventário do artefato original de M01 confirmou que contém capturas do Desktop, relatórios de testes e inventário de WebView2. Nenhum arquivo do artefato corresponde ao SHA-256 do HTML aprovado. A comparação de fidelidade continua vinculada à cópia privada. [Artefato de M01](https://github.com/Kgasil/aeris/actions/runs/46450472096/artifacts/15394550794)

Em 02/12/2026, o responsável forneceu o HTML e a verificação encontrou o mesmo SHA-256 do roadmap. A comparação foi feita pela leitura local. O original e seus scripts permanecem fora do repositório público e do CI.

## Primeira revisão da tela inicial

- Em [65eb07c](https://github.com/Kgasil/aeris/commit/65eb07c631e12c37d729a69a97f6154ae916bc21), a tela inicial ganhou os grupos do menu, o ícone do cabeçalho, o editor centrado de até 800 px, cartões com contorno arredondado, espaçamento de 14 px e acesso às configurações de voz. A transferência de rascunho continua exigindo ação explícita. A paleta já correspondia à referência.
- Os pontos de quebra agora usam a largura da janela. Entre 581 e 900 px, a tela fica com duas colunas e menu de 74 px. A política prevê uma coluna e menu de 54 px até 580 px. A largura mínima Desktop nos testes hospedados mantém esta última faixa fora do ensaio gráfico. A escolha manual de recolher o menu volta a valer acima de 900 px.
- Passaram dez testes focais da interface nativa e 31 testes do Experience. Na regressão, passaram 707 de 711 casos, com quatro ignorados. Os 51 roteiros do Desktop também passaram. A revisão cobre a tela inicial e o menu, com a comparação visual das demais telas e das escalas do Windows ainda pendente. [Capturas](https://github.com/Kgasil/aeris/actions/runs/46882126010/artifacts/15603796907) · [Regressão](https://github.com/Kgasil/aeris/actions/runs/46882126408) · [Roteiros](https://github.com/Kgasil/aeris/actions/runs/46882126334)
- Outra execução capturou apenas a área do aplicativo, sem a área de trabalho do runner. As imagens incluem o tema escuro em 992 × 688 e o tema claro em modo compacto a 900 × 620. O menu recolhido ampliou o espaço de 754 para 918 px na medição hospedada. [Capturas da janela](https://github.com/Kgasil/aeris/actions/runs/46882741813/artifacts/15603837786)

## Navegação e Central de ajuda

- A comparação local com o HTML aprovado confirmou os dois grupos e as 13 entradas do menu na mesma ordem. O painel de navegação rola por mouse e teclado e traz a entrada focada para dentro da área visível. O rodapé fica fixo. A Central de ajuda reúne sete tópicos com atalhos para as funções existentes e acesso aos 50 guias da biblioteca. Feedback abre um rascunho local para revisão antes de qualquer envio.
- A primeira execução identificou uma regressão no teste de inicialização com o menu recolhido. A correção liberou os rótulos de marca nesse estado e os restaurou ao expandir. Na revisão [d71a8da](https://github.com/Kgasil/aeris/commit/d71a8da1374103ecba9b0d56008bd3750bbc0774), passaram 12 testes focais, 31 testes do Experience, 709 de 713 casos de regressão com quatro ignorados e 51 roteiros de interface com dados fictícios. O workflow M02 passou com 64 testes focais. [Interface e capturas](https://github.com/Kgasil/aeris/actions/runs/46889688107/artifacts/15607743468) · [Regressão](https://github.com/Kgasil/aeris/actions/runs/46889688113) · [Roteiros](https://github.com/Kgasil/aeris/actions/runs/46889688100) · [M02](https://github.com/Kgasil/aeris/actions/runs/46889688105)
- A captura da Central de ajuda mostra a rolagem até as últimas entradas a 992 × 570. A tela inicial foi capturada a 992 × 688. São imagens do código-fonte no runner Windows. As preferências abrem janelas nativas, a Central usa um painel de leitura integrado e a barra de rolagem segue o estilo do Tk. A comparação das demais telas e das escalas do Windows continua aberta.

## Ensaio isolado de WebView2

O código de [2fe5cb1](https://github.com/Kgasil/aeris/commit/2fe5cb14850b8c3d4526bcf69b5f435d8802260c) executou três processos com perfis novos. O Windows Server 2022 disponibilizou o runtime 131.0.2903.86. Cada execução carregou HTML sintético em memória, aceitou uma mensagem autorizada, recusou três mensagens com ação, sessão ou campos fora do esperado e bloqueou a navegação a outra origem. O botão recebeu foco no DOM e a resposta apareceu na região de status. A biblioteca e a interface do Desktop seguiram no percurso existente. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46635284639)

| Execução no mesmo runner | Tempo até o runtime | Tempo até a resposta | Memória residente do host |
| --- | --- | --- | --- |
| 1 | 8,79 s | 10,89 s | 51,57 MiB |
| 2 | 0,38 s | 1,93 s | 50,64 MiB |
| 3 | 0,48 s | 1,91 s | 51,20 MiB |

O relógio começa na entrada do host depois do carregamento inicial do CLR. Os perfis eram novos, com cache do sistema fora do controle. Os registros incluem amostras dos processos do WebView2 sem somar páginas compartilhadas. Ainda faltam a referência aprovada, a integração de produção, o percurso com teclado e leitor de tela, a medição do aplicativo completo, o cliente Windows e a revisão de empacotamento e de direitos. [Resultados brutos](https://github.com/Kgasil/aeris/actions/runs/46635284639/artifacts/15481323301)

## Prévia dos temas em Aparência

- Em 05/12/2026, a janela do Redesign passou a mostrar amostras lado a lado dos temas Escuro e Claro com as cores da barra lateral, do cartão e do realce do HTML aprovado.
- O Windows hospedado confirmou a exibição em 450 × 420, o uso de cada amostra e a alteração do tema apenas após Salvar. A revisão `803dcff7197f3f84aa7c174331ab66a01d63b0e3` passou em 13 testes do Redesign e 31 testes de experiência. [Workflow M01](https://github.com/Kgasil/aeris/actions/runs/47471679268)

## Remaining
Owner visual review; actual Windows client at DPI/scales and screen-reader behavior; full architecture comparison if a web wrapper is pursued; remaining 23-requirement stages unchanged. No grade or release certification. No modifications to main, releases or public site; no build or deployment. Next M02 may proceed in parallel with documented unresolved visual/architecture review only if owner chooses; preserve fallback.
