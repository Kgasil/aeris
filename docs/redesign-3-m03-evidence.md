# M03 — Motor de IA e catálogo de modelos

Estado em 30/11/2026: em andamento. Base: bfdc459b90e41aee9ccda52de68662f6e0fd816d. O registro do M02 permite iniciar o M03 com as pendências físicas de Windows e de validação visual do M01 em aberto.

## Validação da resposta local em streaming

- Corrigida a validação de fragmentos NDJSON em `desktop/aeris/companion.py`. O caractere NUL real é rejeitado antes de chegar ao callback de exibição. A sequência textual literal barra invertida + zero é preservada.
- Regressão em `desktop/tests/test_companion.py`: a nova verificação reproduziu os dois comportamentos incorretos no código anterior. Após a correção, 10 testes da suíte Companion passaram em Python no Windows, com transporte HTTP simulado e módulos obtidos da branch. Foram verificadas a rejeição antes da exibição e a liberação da conexão. Sem execução de modelo, interface ou benchmark neste incremento.
- Reversão: reverter o commit deste incremento e seu teste em conjunto.

## Pendências

- M03: catálogo com tags, licenças e requisitos verificados, roteamento, controles de contexto, benchmarks frios/quentes, provedores externos com credenciais protegidas e consentimento. Nenhuma avaliação de qualidade atribuída.
- Protótipo aprovado: arquivo e hash constam do roadmap. A cópia privada ainda precisa ser localizada e conferida antes das alterações que dependem de fidelidade visual.
- Site institucional permanece no M11. A aplicação Web autenticada tem requisitos próprios nos marcos M09–M10.
