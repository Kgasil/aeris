# Aeris 3.0 — matriz de validação do código-fonte

Validação em 30/11/2026. As rotas dos 50 itens do catálogo, a regressão do Desktop e os roteiros gráficos foram exercitados no código-fonte. Este documento consolida o alcance observado e as verificações necessárias para homologação.

## Evidências

- Os IDs 01–20 têm validação e pendências por ferramenta na [matriz de M05](redesign-3-m05-matrix.md).
- Em Windows Server 2022, Python 3.14.10, a regressão de `c67fe09` descobriu 688 testes. 684 passaram e quatro foram ignorados. O teste de integração abriu as janelas do catálogo com as permissões inicialmente vazias. Os testes de roteamento preservaram os 50 IDs. [Regressão do Desktop](https://github.com/Kgasil/aeris/actions/runs/46510341528)
- Os 51 roteiros gráficos em `82d8844` passaram com perfis temporários e dados fictícios. Os roteiros abaixo cobrem operações representativas. Voz, reconhecimento de imagem e integrações externas usam simulação quando indicado. [Execução e logs](https://github.com/Kgasil/aeris/actions/runs/46510785779)

## M06 e M07 · IDs 21–50

| ID · ferramenta | Roteiro | Operação observada | Validação residual representativa |
| --- | --- | --- | --- |
| 21 · Translate | `smoke_translate` | Tradução de frase do guia e revogação da permissão de cópia. | Avaliar traduções livres e idiomas com os modelos opcionais disponíveis. |
| 22 · Voice | `smoke_voice` | Início condicionado à permissão e interrupção de um processo de voz simulado após revogação. | Confirmar voz e saída audíveis no Windows cliente. |
| 23 · Text | `smoke_text` | Transformação do texto local, invalidação após edição e permissão de cópia. | Validar revisão opcional com Ollama real e textos em PT-BR, EN e ES. |
| 24 · Email | `smoke_email` | Criação de rascunho e cópia confirmada para o clipboard do runner. | Verificar uso por teclado e leitura da prévia no Windows cliente. |
| 25 · Meeting | `smoke_meeting`, `smoke_meeting_integration` | Reunião salva, plano de ação e transferência revisada. A regressão também verificou exportação da ata fictícia em UTF-8. | Homologar captação, transcrição e ata completa com áudio consentido. |
| 26 · Learn | `smoke_learn` | Criação de trilha, inclusão de tópicos e atualização do progresso. | Validar cópia e retomada de uma trilha no perfil Windows cliente. |
| 27 · Research | `smoke_research` | Criação, alteração de estado, filtro e prévia de uma referência. | Conferir navegação por teclado com referências longas. |
| 28 · Flashcards | `smoke_flashcards` | Filtro por baralho, revelação de resposta e registro de avaliação. | Validar revisão contínua e legibilidade em janelas compactas. |
| 29 · Pronounce | `smoke_pronounce` | Exercícios por idioma e revogação com processo de síntese simulado. | Confirmar voz e pronúncia audíveis nas instalações compatíveis. |
| 30 · Accessibility | `smoke_accessibility` | Navegação por linhas, destaque e alto contraste com mudança de tema. | Validar Narrador, zoom e escalas de tela em Windows cliente. |
| 31 · Copilot | `smoke_copilot` | Prévia de lembrete, confirmação de tarefa e proteção contra confirmação duplicada. | Testar entrada física por voz e revisar ambiguidades reais de linguagem. |
| 32 · Context | `smoke_context` | Salvamento de registro e confirmação para compor a prévia. | Validar composição com entradas longas e revisão pelo teclado. |
| 33 · Interview | `smoke_interview` | Salvamento de resposta, navegação e descarte rejeitado de rascunho. | Conferir sequência longa com teclado e leitor de tela. |
| 34 · Search | `smoke_integration`, `smoke_permissions` | Busca em dados locais fictícios, controle de escopo e invalidação ao revogar. | Verificar ajustes de legibilidade e uso por teclado no layout final. |
| 35 · Debug | `smoke_debug` | Diagnóstico estático, navegação até linha e invalidação ao editar. | Conferir apresentação de mensagens compridas no cliente. |
| 36 · Data | `smoke_data` | Leitura consentida de CSV fictício e contagem de registros e duplicatas. | Validar limites de tamanho, codificações e memória em cliente. |
| 37 · Dashboard | `smoke_dashboard` | Agregação de CSV fictício, mudança para soma e renderização do gráfico. | Verificar contraste e interpretação do gráfico no cliente. |
| 38 · Report | `smoke_report` | Geração de resumo e total após trocar agrupamento e operação. | Conferir relatórios extensos, foco e leitura no cliente. |
| 39 · Calculator | `smoke_calculator` | Operações decimais, erro de divisão por zero e cálculo de markup. | Confirmar uso por teclado e legibilidade com o layout final. |
| 40 · Decision | `smoke_decision` | Classificação de alternativas, mudança de peso e redimensionamento dos critérios. | Validar uma matriz maior com teclado e escalas de tela. |
| 41 · Documents | `smoke_documents` | Extração de documento fictício e remoção da prévia após revogação. | Testar tipos, codificações e tamanhos suportados no Windows cliente. |
| 42 · Organizer | `smoke_organizer` | Agrupamento de arquivos fictícios em pasta selecionada, com consentimento. | Verificar leitura de diretórios maiores e navegação por teclado. |
| 43 · Drop | `smoke_drop` | Registro dos caminhos selecionados e cópia confirmada no runner. | Conferir integração de seleção no cliente e comportamento com caminhos longos. |
| 44 · Compare | `smoke_compare` | Comparação de textos e arquivos fictícios, com invalidação ao editar. | Validar legibilidade de diferenças longas e navegação. |
| 45 · Lens | `smoke_lens` | Prévia de imagem selecionada e resposta de OCR simulada. | Validar OCR local real com motor, idiomas e imagens autorizados. |
| 46 · Privacy | `smoke_privacy` | Painel local, revogação confirmada, máscara e limpeza com preservação do clipboard do runner. | Revisar escopo, legibilidade e foco no layout aprovado. |
| 47 · Link | `smoke_link` | Análise estrutural de URL, troca de endereço e limpeza de relatório. | Revisar mensagens no cliente e clareza de que a análise não atesta o destino. |
| 48 · Verify | `smoke_verify` | Conferência de hash de arquivo fictício e invalidação após mudança ou revogação. | Verificar arquivos maiores e interrupção no Windows cliente. |
| 49 · Permissions | `smoke_permissions` | Concessão de escopo, acesso condicionado, revogação imediata e limpeza de sessão. | Validar fluxos sensíveis e consentimento com o layout final. |
| 50 · Metadata | `smoke_metadata` | Leitura de metadados de PNG fictício, remoção da prévia e revogação ao desativar. | Conferir formatos suportados, limites e clareza sobre dados sensíveis. |

## Homologação pendente

1. Comparar o Desktop atual com a cópia aprovada do protótipo. Conferir primeiro o SHA-256 do [roadmap](redesign-3-roadmap.md). Revisar telas equivalentes no mesmo tema, tamanho e escala, incluindo menu aberto e recolhido, navegação por teclado e áreas de conteúdo.
2. Executar os fluxos com efeitos físicos e dados fictícios no Windows cliente. Inclui microfone, fones, seleção de dispositivo, captura autorizada, OCR e instalação e desinstalação do candidato.
3. Validar o serviço Web privado na infraestrutura autorizada. Testar autenticação, revogação, isolamento de dados e os limites de APIs por recurso.
4. Qualificar o candidato distribuível com licença, integridade, proteção atualizada e revisão independente, vinculadas aos bytes exatos do pacote. Registrar a aceitação do responsável e a pontuação exigida antes de qualquer publicação.
