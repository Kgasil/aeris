# M05 — Matriz funcional das 20 primeiras ferramentas

Verificação em 30/11/2026 sobre o Desktop do checkpoint `ea8503c`. O GitHub mostra que esse checkpoint altera apenas dois documentos desde `b39ee36`, código-fonte exercitado no Windows Server 2022 pelo workflow de regressão. O escopo desta matriz é o código-fonte do Desktop com dados fictícios. O aceite visual, os testes em cliente Windows e os efeitos externos marcados como pendentes continuam abertos. [Comparação dos commits](https://github.com/Kgasil/aeris/compare/b39ee361b54d86099286559fdcfd2c5296331fef...ea8503cb537f13c89cb90409de5c3652c00f78ad) · [Regressão hospedada](https://github.com/Kgasil/aeris/actions/runs/46472214198/job/142036814434)

## Execuções e alcance

- Windows 11 x64 build 26200, Python 3.13.5. A regressão focal sem interface descobriu **158 testes, 156 passaram e dois foram ignorados**. As duas exclusões se aplicam às verificações de ausência de DPAPI fora do Windows. A amostra de Health e as verificações nativas de DPAPI para Vault, Backup e armazenamento protegido rodaram com dados fictícios e arquivos temporários.
- Windows Server 2022, Python 3.14.10. O log hospedado registrou **671 testes, 667 passaram e quatro foram ignorados**. A biblioteca em Tk entregou os 50 IDs aos callbacks esperados. O teste integrado de `ExperienceHub` abriu e fechou as ferramentas e verificou ausência de permissões concedidas após a abertura. O teste de `RedesignHub` percorreu a abertura real da Calculadora e a alternância entre cartões e lista.
- Nesta revisão, `RedesignHub.open_library_tool` foi chamado sem janelas com callbacks substituídos para cada um dos 20 IDs. Foram observados **20 destinos esperados**. A inspeção do catálogo e dos guias encontrou **20 de 20** registros com cinco seções preenchidas. Essa checagem observa o roteamento e a presença do conteúdo. A operação completa de cada ferramenta tem a cobertura indicada na tabela.
- Os scripts `smoke_*` indicados abaixo são roteiros de verificação adicionais do repositório. O registro original do M05 documenta execuções locais anteriores de Checklist, Copilot, integração com Meeting, armazenamento protegido e salvamento automático. A rodada local desta matriz foi sem Tk, microfone, navegador, acesso à rede ou área de transferência do Windows. [Evidências originais de M05](redesign-3-m05-evidence.md)
- O primeiro workflow hospedado de fluxos aprovou 23 de 24 roteiros. O de Backup falhou porque a fixture usava o tema escuro padrão antes de exportar, embora esperasse restaurar o claro. A fixture passou a gravar o tema claro primeiro, troca para escuro antes de restaurar e agora passou em Windows cliente com arquivo fictício. [Primeiro workflow](https://github.com/Kgasil/aeris/actions/runs/46509549567)
- No workflow ampliado, os 51 roteiros executados no Windows Server 2022 passaram, incluindo Backup após o ajuste. O lote percorre as quatro categorias desta matriz e cobre fluxos representativos de Comunicação, Inteligência, Aprendizado, Negócios, Arquivos e Segurança. Os efeitos simulados permanecem identificados por ferramenta. [Execução final](https://github.com/Kgasil/aeris/actions/runs/46510341562) · [Artefato de evidências](https://github.com/Kgasil/aeris/actions/runs/46510341562/artifacts/15422591832)

## Ferramentas essenciais

Todos os cartões ficam em **Ferramentas** no Redesign 3.0. **Como usar** abre o tutorial do cartão. Para as janelas de ferramenta, **Abrir** passa por `open_friendly`, ativa o módulo quando necessário e abre a ferramenta existente após a ativação.

| ID e cartão | Destino do botão Abrir | Prova funcional aprovada | Verificação residual |
| --- | --- | --- | --- |
| 01 Hub · Início | `navigate("chat")` e marcação em Recentes | `test_registry` e `test_foundation.PreferencesTests` conferiram catálogo, filtros, preferências e migração. No CI, `test_hub_preserves_selection_and_keyboard_open` abriu Health pelo teclado, e `test_registry_and_home` e `test_draft_handoff_no_automatic_send` verificaram o shell Redesign e a transferência de rascunho. | Percurso do cartão Início até Conversar e volta ao catálogo na avaliação visual do cliente. |
| 02 Spotlight · Atalho flutuante | `open_appearance()` e marcação em Recentes. A ativação do ícone ocorre nas opções de aparência. | Os quatro casos de `test_spotlight` cobriram cantos, área disponível e posição do painel. No CI, `test_spotlight_keyboard_controls` verificou foco, menu por teclado e fechamento do painel. | Validar área de trabalho do cliente com múltiplos monitores, DPI e outras janelas. Roteiro `smoke_spotlight_isolated`. |
| 03 Health · Estado do aplicativo | `HealthWindow` | Os sete casos de `test_health` passaram, incluindo amostra do processo, conjunto residente nativo do Windows e tratamento de métrica indisponível. No CI, `test_health_finish_after_disable` descartou a amostra quando o módulo foi desativado. | Medição repetida pelo botão na máquina cliente. Roteiro `smoke_health`. |
| 04 Backup · Cópias de segurança | `BackupWindow` | Os nove casos de `test_backup` passaram, incluindo restauração de nota fictícia com DPAPI real, recusa de pacote alterado, bloqueio e preservação da cópia anterior. No CI, `test_backup_changed_after_inspection_is_rejected` recusou a restauração após trocar os bytes. | A redação do guia foi corrigida nesta revisão para descrever a exportação dos itens disponíveis e a seleção de item na restauração. Validar o diálogo no cliente e DPAPI com conta Windows diferente. Roteiro `smoke_backup`. |
| 05 Bridge · Fluxos de trabalho | `BridgeWindow` | Os seis casos de `test_bridge` passaram para expansão, tradução local, bloqueio sem concessão e gravação confirmada. No CI, os testes `test_bridge_rejects_unprocessed_input_change` e `test_bridge_rejects_changed_title_during_confirmation` recusaram prévias obsoletas. | Verificar operações escolhidas e cópia autorizada no cliente. Roteiro `smoke_bridge`. |

## Produtividade

| ID e cartão | Destino do botão Abrir | Prova funcional aprovada | Verificação residual |
| --- | --- | --- | --- |
| 06 Focus · Concentração | `FocusWindow` | Os seis casos de `test_focus` passaram para iniciar, pausar, retomar, concluir uma vez e recusar sessão duplicada. No CI, `test_focus_presets_do_not_interrupt_active_timer` preservou o contador ativo. | Validar o sinal sonoro opcional e a experiência após suspensão do cliente. Roteiro `smoke_focus`. |
| 07 Workspace · Espaço de trabalho | `WorkspaceWindow` | Os cinco casos de `test_workspace` passaram, incluindo filtro de ferramentas sem abertura automática, permissão individual e despacho de URL para função injetada. No CI, `test_workspace_changed_during_delete_is_not_deleted` preservou o registro alterado. | Validar o painel rápido e o encaminhamento ao navegador real com URL fictícia. Roteiro `smoke_workspace`. |
| 08 Checklist · Lista de tarefas | `ChecklistWindow` | Os oito casos de `test_checklist` passaram. `test_protected_storage` e `test_autosave` cobriram prazo datado, cópia antiga, DPAPI real e conflitos. No CI, `test_date_entry_render_edit_and_clear`, `test_checklist_priority_filter_and_selection` e os testes de Copilot verificaram Tk, prioridade, prévia, confirmação e desfazer. | Ditado físico no cliente com revisão humana. O fluxo gráfico de Checklist e os quatro smokes associados constam das evidências originais. |
| 09 Reminder · Lembretes | `ReminderWindow` | Os seis casos de `test_reminder` passaram para agendamento, disparo único em relógio de teste, alterações, cancelamento e vencimento. No CI, `test_reminder_cannot_reschedule_or_cancel_after_deadline` verificou a transição de estado com a janela aberta. | Conferir aviso visual genérico com relógio real e comportamento após suspensão. Roteiro `smoke_reminder`. |
| 10 Routine · Rotinas | `RoutineWindow` | Os seis casos de `test_routine` passaram para sequência local, validação do limite, permissão e ordem das etapas. No CI, `test_routine_stale_input_before_event_dispatch` e `test_routine_replaced_preview_during_confirmation` bloquearam ações com entrada ou prévia alteradas. | Verificar o fluxo e a cópia consentida com referência fictícia no cliente. Roteiro `smoke_routine`. |

## Memória

| ID e cartão | Destino do botão Abrir | Prova funcional aprovada | Verificação residual |
| --- | --- | --- | --- |
| 11 Vault · Cofre | `VaultWindow` com DPAPI no Windows | `test_vault` teve sete aprovações e uma exclusão fora do alvo. Incluiu DPAPI real, bloqueio, falha fechada e preservação em erro de gravação. No CI, `test_vault_delete_rechecks_record_and_lock_clears_counter` usou backend de teste e bloqueou exclusão obsoleta. | Fluxo visual completo e migração de perfil no cliente. Roteiro `smoke_vault`. |
| 12 Capture · Anotações | `CaptureWindow` em sessão | `test_capture_crud_callback`, `test_isolation` e `test_search` verificaram CRUD, isolamento, atualização de índice e busca com escopo. No CI, `test_capture_stale_delete_and_removed_record` bloqueou exclusão e atualização de registro obsoleto. | Percorrer a inclusão por título na janela e a inclusão pela aba Anotações em Conversar. Roteiro `smoke_integration`. |
| 13 Timeline · Linha do tempo | `TimelineWindow` | Os seis casos de `test_timeline` passaram para ordenação, datas inválidas, filtros, edição e exclusão. No CI, `test_timeline_filters_preserve_visible_selection_and_draft` verificou filtros, seleção e proteção de rascunho. | Verificar legibilidade e foco com a janela estreita. Roteiro `smoke_timeline`. |
| 14 Ideas · Ideias | `IdeasWindow` | Os seis casos de `test_ideas` passaram para criação, estados, edição atômica, filtros e exclusão. `test_ideas_roundtrip` verificou a cópia com backend de teste. No CI, `test_ideas_rejects_stale_open_and_clears_filters` verificou mudança de seleção e limpeza de filtros. | Conferir o salvamento protegido de uma ideia completa no cliente. Roteiro `smoke_ideas`. |
| 15 Bookmarks · Favoritos | `BookmarksWindow` com DPAPI no Windows | Os sete casos de `test_bookmarks` passaram para URLs permitidas, edição, bloqueio e revogação com backend e abertura substituídos. No CI, `test_bookmark_changed_during_confirmation_not_opened` e `test_bookmark_revoked_during_confirmation_not_opened` impediram o encaminhamento em condições obsoletas. | Validar desbloqueio, gravação DPAPI e confirmação seguida de abertura real do navegador. Roteiro `smoke_bookmarks`. |

## Ações rápidas

| ID e cartão | Destino do botão Abrir | Prova funcional aprovada | Verificação residual |
| --- | --- | --- | --- |
| 16 Autofill · Preenchimento de formulários | `AutofillWindow` com DPAPI no Windows | Os cinco casos de `test_autofill` passaram para restrição de campos, persistência com backend de teste, bloqueio e liberação de cópia. No CI, `test_autofill_explicit_fields_and_changed_selection` verificou campo explícito e rejeitou seleção alterada. | Gravação DPAPI e cópia autorizada no cliente com perfil fictício. Roteiro `smoke_autofill`. |
| 17 Clipboard · Área de transferência | `ClipboardWindow` | Os cinco casos de `test_clipboard` passaram com leitura e escrita injetadas, incluindo deduplicação, fixação, limite e negação sem I/O. No CI, `test_clipboard_pinned_filter_and_selection` e `test_clipboard_removed_during_confirmation_not_written` verificaram filtro e condição de cópia obsoleta. | Validar leitura e escrita consentidas em uma sessão de teste do Windows. Roteiro `smoke_clipboard`. |
| 18 Snippets · Textos rápidos | `SnippetsWindow` | `test_snippets_search_exact_content` e `test_invalid_and_limits` preservaram texto, busca, campos e limites. No CI, `test_snippets_changed_during_confirmation_not_written` recusou a cópia após alteração. | Copiar texto fictício quando houver concessão e confirmação no cliente. Roteiro `smoke_integration`. |
| 19 Expand · Expandir texto | `ExpandWindow` | Os cinco casos de `test_expand` passaram para regras padrão, edição, limites e aplicação sem recursão. No CI, `test_expand_changed_rules_during_confirmation_not_written` bloqueou cópia obsoleta. | Verificar prévia e cópia autorizada no cliente. Roteiro `smoke_expand`. |
| 20 Convert · Conversor | `ConvertWindow` | Os oito casos de `test_convert` passaram para conversões, limites de temperatura, identidade e ida e volta de todas as unidades do catálogo. No CI, `test_convert_inverse_and_stale_result` verificou inversão e invalidação de saída. | Executar o exemplo do guia, 2 m para 200 cm, no cliente, inclusive com teclado e escala de texto. Roteiro `smoke_convert`. |

## Reprodução

Na pasta `desktop`, a regressão local sem janela usa o comando abaixo. `-v` imprime o resultado de cada teste.

```powershell
$suite = @('registry','foundation','permissions','spotlight','health','backup','bridge',
           'focus','workspace','checklist','protected_storage','autosave','reminder',
           'routine','vault','timeline','ideas','bookmarks','autofill','clipboard',
           'expand','convert','search')
$modules = $suite | ForEach-Object { "tests.test_$_" }
python -m unittest -v @modules
```

O workflow hospedado executou `python -m compileall -q aeris tests` e `python -m unittest discover -s tests -v` na mesma pasta. Os nomes na tabela podem ser conferidos no log do passo **Desktop functional and security regression**. Para reproduzir um roteiro gráfico listado, use `python -m tests.smoke_nome` em um Windows de teste e siga os escopos de I/O de cada script. [Configuração do workflow](../.github/workflows/redesign3-m03.yml) · [Log do workflow](https://github.com/Kgasil/aeris/actions/runs/46472214198/job/142036814434)

Resultado do recorte 01–20: todos têm rota registrada, guia detalhado e pelo menos uma evidência funcional automatizada. A homologação do percurso completo cartão → guia → operação em cada ferramenta requer execução individual no cliente, incluindo os efeitos físicos ou externos identificados. A matriz registra cobertura de código-fonte e serve de roteiro para esse aceite.
