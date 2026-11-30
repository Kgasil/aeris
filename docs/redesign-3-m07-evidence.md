# M07 — Controles de acesso em lote

Estado em 30/11/2026: incremento de código-fonte. Demais fluxos de M07, dashboard de privacidade, configurações e homologação continuam abertos.

- **Permissões** oferece **Autorizar todos nesta sessão** e **Revogar todos os acessos**, com resumo do alcance e confirmação para cada ação em lote. A autorização padrão continua vazia. Os controles individuais continuam disponíveis.
- A mudança é aplicada em memória em uma única revisão, com a atualização dos consumidores de permissões existentes. Mudanças enquanto a confirmação está aberta invalidam a operação. Revogar interrompe a atividade quando o consumidor depende da permissão. Dados já transferidos permanecem sob controle dos destinos.
- As permissões do Windows e confirmações por operação continuam aplicáveis. O chat externo, por exemplo, exige revisão e confirmação por envio, mesmo com autorização da sessão.
- A suíte local de permissões e privacidade executou nove testes sem interface. A checagem de sintaxe do Desktop passou. Os testes Tk da confirmação foram incluídos na regressão remota. A execução local que abria janelas foi encerrada a pedido do responsável.

Reverter o controle e os testes em conjunto. A autorização em lote é descartada ao encerrar a sessão.
