# M03 — Motor de IA e catálogo de modelos

Estado em 30/11/2026: implementação de código-fonte entregue para revisão. Base anterior ao M03: bfdc459b90e41aee9ccda52de68662f6e0fd816d. O M02 permite iniciar o M03 com as pendências físicas de Windows e de validação visual do M01 em aberto.

## Validação da resposta local em streaming

- Corrigida a validação de fragmentos NDJSON em `desktop/aeris/companion.py`. O caractere NUL real é rejeitado antes de chegar ao callback de exibição. A sequência textual literal barra invertida + zero é preservada.
- Regressão em `desktop/tests/test_companion.py`: a nova verificação reproduziu os dois comportamentos incorretos no código anterior. Após a correção, 10 testes da suíte Companion passaram em Python no Windows, com transporte HTTP simulado e módulos obtidos da branch. Foram verificadas a rejeição antes da exibição e a liberação da conexão. Sem execução de modelo, interface ou benchmark neste incremento.
- Reversão: reverter o commit deste incremento e seu teste em conjunto.

## Catálogo, roteamento e controles no Desktop

- **Conversar → Configurar IA → Catálogo e desempenho** abre 13 tags locais com ficha oficial, licença, tamanho aproximado e sugestão baseada na RAM e no disco. Os limites de RAM e de disco são estimativas de operação. As tags do catálogo são mutáveis. Os modelos podem ter condições próprias de uso.
- O catálogo oferece baixar e testar, localizar modelos instalados, escolher por atividade, aquecer com teste curto, medir duas respostas e remover do armazenamento gerenciado. A remoção exige confirmação, inventário de propriedade exclusiva e processo próprio em execução. Redirecionamentos e entradas irregulares bloqueiam a remoção. Os downloads e a instalação opcional continuam pelo fluxo M02.
- Conversa, tarefas, visão, atas e modo de programação podem usar modelos escolhidos explicitamente nesta sessão. O modelo principal é o padrão até haver escolha por atividade. A medição informa latência até o primeiro texto, duração total e, quando disponíveis, carga e tokens/s reportados pelo Ollama. O app não descarrega uma instância compartilhada para simular partida fria. O aquecimento e a medição enviam somente uma saudação de teste.
- O histórico enviado pelo chat local é limitado por bytes e preserva pares recentes. O contexto do Ollama é limitado a 4.096 tokens e a geração a 512. O corte de histórico usa bytes como aproximação. A leitura progressiva tem limites de tamanho, eventos e tempo. O cancelamento fecha a leitura bloqueada e descarta resultados tardios.

## Chat externo opcional

- A janela separada usa uma permissão de sessão própria e confirmação por envio com destino, modelo e aviso de custos e retenção. Envia apenas o texto do editor separado. A conversa local, imagens, arquivos, voz e ferramentas continuam fora desse fluxo.
- O adaptador compatível com Chat Completions usa HTTPS com destino público, validação de certificado/nome, endereços públicos fixados por requisição e sem redirecionamentos automáticos. A chave pode ficar só na sessão ou ser salva com DPAPI, vinculada ao destino/modelo. Sem credenciais no repositório. A solicitação de `store: false` depende da implementação do provedor. Cancelar localmente não revoga dados já transmitidos nem cobranças do provedor.

## Diagnóstico e benchmark

- Em Windows cliente com AMD Ryzen 5 5600, 17.127.649.280 bytes de RAM e Radeon RX 580 2048SP, o Ollama 0.40.19 executou `qwen2.5vl:3b` em Vulkan com 37/37 camadas. Manifesto em cache SHA-256 `85ba0d3634ea7ffa04c0d5d39d7830c94a69c5c63fdb5e4bf1af6251440aae96`. Servidor temporário em loopback sem nuvem, cópia isolada do manifesto e blobs existentes protegidos contra gravação e remoção durante o teste. Nenhuma instalação ou download novo.
- A primeira partida fria excedeu o antigo limite de 45 s antes dos headers. Uma repetição diagnóstica com limite de 180 s mediu 80,301 s até o primeiro texto, 80,414 s totais, 78,429 s de carga e 28,89 tokens/s. A segunda requisição, com o modelo residente, mediu 0,106 s até o primeiro texto, 0,513 s totais e 29,50 tokens/s. A API reportou 2.760.806.235 bytes de modelo residente em VRAM. Um par de amostras, apenas texto fictício, com cache do SO preservado.
- O limite do produto em streaming foi atualizado para 180 s com cancelamento durante leituras bloqueadas. O novo teste usa um servidor de fixture local que aguarda antes dos headers e verifica a interrupção.
- Com o limite final, em Windows 11 Pro build 26200, a primeira resposta levou 35,810 s até o primeiro texto e 36,195 s no total. Com o modelo residente, foram 0,047 s e 0,448 s, respectivamente. Geração de 29,70 e 29,90 tokens/s. O pico amostrado dos processos do Ollama foi 2.384.781.312 bytes de memória residente em 333 medições. A soma pode contar páginas compartilhadas. Também houve uma tentativa de iniciar o servidor que excedeu o limite do script de medição antes da inferência. [Medições em JSON](../integration-evidence/redesign3-m03/local-model-benchmark.json)
- Regressão completa em Windows cliente com Python 3.13.5, sobre a árvore de M03 antes dos últimos ajustes de altura das janelas: 630 testes descobertos, 622 passaram e oito foram ignorados. Na revisão visual, catálogos e chat externo perdiam o status inferior em janelas compactas. Após a correção, a suíte focal final executou 63 testes, 62 passaram e um foi ignorado por indisponibilidade de privilégio para criar links simbólicos. A varredura de árvore e as demais proteções de remoção foram verificadas em testes com arquivos temporários.
- Capturas de janelas nativas com perfil temporário e dados fictícios. Nenhum provedor externo foi consultado nas capturas ou nos testes. [Catálogo](../integration-evidence/redesign3-m03/m03-catalogo-hardware-simulado.png) · [Chat externo escuro](../integration-evidence/redesign3-m03/m03-chat-externo-simulado.png) · [Chat externo claro e compacto](../integration-evidence/redesign3-m03/m03-chat-externo-claro-compacto-simulado.png)
- GitHub Actions confirmou o código exato de [64d9a4d](https://github.com/Kgasil/aeris/commit/64d9a4d420066c3732ab58a40ae00276406c3a62). 632 testes descobertos, 628 passaram e quatro foram ignorados. [Workflow de fonte de M03](https://github.com/Kgasil/aeris/actions/runs/46457587886)

## Reversão

Reverter o commit do motor, catálogo e chat externo como unidade. Se uma chave externa tiver sido guardada, use **Remover chave guardada** antes da reversão. A reversão do código não remove modelos baixados nem credenciais DPAPI já gravadas.

## Pendências

- Homologação com provedores externos reais e seus custos/retenção, remoção e download real de modelos adicionais, repetição do benchmark em outros modelos e máquinas, e avaliação da visão e do assistente por voz. Nenhuma nota de qualidade atribuída.
- Protótipo aprovado: arquivo e hash constam do roadmap. A cópia privada ainda precisa ser localizada e conferida antes das alterações que dependem de fidelidade visual.
- O site institucional está previsto no M11. A aplicação Web autenticada tem requisitos próprios nos marcos M09–M10.

## Referências

- [API de chat do Ollama](https://docs.ollama.com/api/chat), [listagem de modelos](https://docs.ollama.com/api/tags) e [remoção de modelo](https://docs.ollama.com/api/delete).
- [Tag do modelo medido](https://ollama.com/library/qwen2.5vl:3b), [Chat Completions](https://developers.openai.com/api/reference/resources/chat) e [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata).
