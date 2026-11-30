# M05 — Biblioteca de ferramentas

Estado em 30/11/2026: biblioteca e tarefas implementadas em código-fonte, com 20 guias detalhados em PT-BR. A homologação funcional individual dos 20 fluxos e a avaliação visual pelo responsável continuam abertas.

## Implementação

- `desktop/aeris/tool_library_ui.py` apresenta os 50 itens do catálogo original por cartão. A pesquisa reutiliza `CatalogIndex`, cruza nomes, categorias e descrições e ignora acentos. Os filtros usam as dez categorias, as preferências de favoritos e o histórico de aberturas mantido na sessão.
- O cartão exibe a descrição e despacha para a operação existente do Aeris. Os primeiros 20 itens agora têm guias com propósito, requisitos, passos, resultado e diagnóstico. Os outros 30 usam os guias curtos da base. A biblioteca oferece uma, duas ou três colunas conforme a área disponível e acompanha o foco no teclado durante a rolagem.
- A integração isolada em Redesign preserva a interface anterior pelo botão Ver em lista. A biblioteca usa o mesmo filtro de pesquisa para preservar os atalhos existentes. A alternância de tema reutiliza a paleta oficial.
- O Checklist aceita prazo opcional com edição e validação, preserva a prioridade e restaura cópias antigas e novas. Snapshots sem prazo mantêm a estrutura antiga. Versões antigas rejeitam cópias datadas. Preserve o backup anterior antes de reverter.
- Uma solicitação como “Adicione revisar proposta à lista Trabalho para amanhã com prioridade alta” gera uma prévia local com data e prioridade. A lista precisa existir. Nomes ambíguos pedem aspas. Digitação e ditado autorizado usam o mesmo fluxo de revisão, sem lembrete automático. Desfazer opera somente na última tarefa criada por esse fluxo se a tarefa, o armazenamento e as permissões não tiverem mudado.

## Evidências

- Windows x64 10.0.26200, Python 3.13.5. `python -m unittest discover -s tests -p test_tool_library_ui.py`: 5/5. Os testes conferem os 50 IDs, encaminhamento a callbacks, pesquisa, dez categorias, favoritos, recentes, arranjo 3/2/1 e remoção segura do observador da pesquisa ao fechar.
- `python -m unittest discover -s tests -p test_redesign3.py`: 7/7 no checkout isolado com a integração. A Calculadora abriu sua janela real e apareceu nos recentes. A lista anterior e o retorno à biblioteca foram exercitados.
- Regressão focal integrada em Windows com 93 testes descobertos, 92 aprovados e um ignorado por exigir Linux. Inclui a criação de uma tarefa datada pelo chat sem chamar IA, a confirmação e o desfazer, Tk nativo, análise de ambiguidades e DPAPI em dados fictícios.
- Foram executados cinco fluxos gráficos existentes de Checklist, Copilot, integração com Meeting, armazenamento protegido e salvamento automático. [Biblioteca nativa](../integration-evidence/redesign3-m05/m05-biblioteca.png) · [Guia do Checklist](../integration-evidence/redesign3-m05/m05-guia-checklist.png)
- A regressão hospedada confirmou o código de [69061b1](https://github.com/Kgasil/aeris/commit/69061b189cd30c11af2822ff7ac324ab4934ded0). 664 testes descobertos, 660 aprovados e quatro ignorados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46470495915)
- Não foi feita auditoria individual dos 50 módulos, confirmação de fidelidade ao protótipo ou avaliação por leitor de tela neste incremento.

## Reversão

Reverter em conjunto a biblioteca, as alterações de tarefas, o parser e o leitor de snapshots. As preferências usam o formato existente. Os recentes pertencem à sessão. Snapshots com prazo exigem um leitor que reconheça o campo.

A [matriz funcional de M05](redesign-3-m05-matrix.md) lista o destino de cada cartão, a cobertura observada em testes e as verificações ainda necessárias no Windows cliente.
