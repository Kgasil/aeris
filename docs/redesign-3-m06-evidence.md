# M06 — Perguntas por texto no painel de tela

Estado em 30/11/2026: incremento de código-fonte. A migração e os guias dos dez fluxos de Comunicação e Inteligência, as reuniões e a homologação física continuam em aberto.

- Em **Tela → Acompanhar tela**, **Digitar pergunta** abre um campo de texto no painel, independente do microfone. A captura e o modelo ficam vinculados ao rascunho. A imagem é mostrada e a atualização periódica pausa enquanto você escreve, revisa ou aguarda a análise.
- **Revisar pergunta** valida o texto. **Enviar imagem + pergunta** autoriza exatamente a captura revisada com a pergunta ao modelo local. O painel permite descartar o rascunho, interromper o acompanhamento e, com a permissão de voz, ouvir a resposta. Pergunta e resposta concluídas entram no histórico em memória da conversa. A revisão de imagem continua sujeita à permissão de tela.
- Mudança de captura, de modelo, de sessão ou revogação invalida um envio pendente. A revogação de microfone continua aplicável ao ditado. O caminho digitado usa as permissões de tela e IA local. As capturas são periódicas. Ao parar o acompanhamento, a última captura continua disponível para revisão até descarte ou limpeza.
- 47 testes focais em Windows passaram, incluindo congelamento, envio explícito, cancelamento, invalidação por troca de modelo, revogação e caminho sem permissão de microfone. Os testes usaram PNG sintético e modelo simulado. Não houve captura da tela do usuário, gravação de áudio, inferência de imagem real ou verificação de reunião completa.
- A regressão hospedada confirmou o código de [5fc16bd](https://github.com/Kgasil/aeris/commit/5fc16bddddb732561c17dcf52fd58d8859300f78). 666 testes descobertos, 662 passaram e quatro foram ignorados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46471244293)

Reverter a interface, o vínculo de pergunta e os testes deste commit em conjunto. Nenhum arquivo com imagem ou texto de usuário é criado pelo incremento.

## Exportação de atas revisadas

- Em **Reuniões → Prévia da ata salva → Exportar ata em .txt**, escolha um destino local e confirme a gravação. O botão exige a mesma ata salva e a mesma janela de revisão após os diálogos. A exportação grava em UTF-8 os dados que aparecem na prévia.
- O destino deve ter nome novo com extensão `.txt`. Em Windows, unidades remotas, dispositivos e pastas redirecionadas são recusados. A publicação exclusiva preserva arquivos já existentes inclusive quando aparece um arquivo no destino durante a gravação. As checagens de identidade da pasta reduzem corridas de caminho e não substituem controles do sistema contra alterações concorrentes maliciosas.
- O diálogo informa que o arquivo é texto sem proteção. Pastas escolhidas pelo usuário podem ser sincronizadas por outros aplicativos. Uma interrupção abrupta pode deixar um arquivo temporário na pasta escolhida. Para reverter, remova a ação, o escritor e os testes em conjunto. Os arquivos já exportados pertencem ao usuário.
- Em Windows cliente, a suíte de Reuniões sem interface passou em 19 testes e ignorou um teste de link simbólico por privilégio indisponível. O teste Tk pela rota do Redesign confirmou que negar o diálogo deixa o destino vazio e que confirmar escreve a ata exata. Os testes usaram apenas dados fictícios. A captação, a transcrição real e os dez fluxos completos do M06 permanecem abertos.

## Visão local e consentimento da ata

- A análise local passou a aceitar espera total de até 180 s pela resposta. Parar, descartar a captura ou revogar as permissões relevantes cancela a leitura antes dos cabeçalhos e durante o corpo da resposta. O transporte de conversa em streaming usa a mesma leitura cancelável. O Aeris descarta resultados invalidados. O encerramento do socket local não confirma quando o Ollama libera recursos internos.
- Uma execução intermediária com o limite de 180 s levou 70,04 s com `qwen2.5vl:3b` no Ollama 0.40.19 isolado. O modelo identificou um círculo vermelho à esquerda e um retângulo azul à direita no PNG de 352 × 192 gerado em memória. A medição usou o modelo já em cache. A resposta excedeu o limite anterior de 45 s. A medição precede a última alteração no mecanismo de leitura. [Amostra sintética](../integration-evidence/redesign3-m06/vision-benchmark.json)
- A cópia da ata vincula a confirmação à janela de prévia, ao registro e à revisão de permissões. Trocar a prévia ou o armazenamento, revogar e voltar a autorizar, ou excluir a ata durante o diálogo cancela a cópia.
- No Windows cliente, os testes locais de visão, conversa, reuniões e armazenamento descobriram 99 casos. 96 passaram e três foram ignorados por requisito de plataforma ou privilégio de link simbólico. Os testes usaram um servidor de teste em loopback, imagens fictícias e clipboard simulado. A captura da tela real e a transcrição de áudio na máquina cliente continuam abertas.
