# M07 — Controles de acesso em lote

Estado em 30/11/2026: incremento de código-fonte. Demais fluxos de M07, dashboard de privacidade, configurações e homologação continuam abertos.

- **Permissões** oferece **Autorizar todos nesta sessão** e **Revogar todos os acessos**, com resumo do alcance e confirmação para cada ação em lote. A autorização padrão continua vazia. Os controles individuais continuam disponíveis.
- A mudança é aplicada em memória em uma única revisão, com a atualização dos consumidores de permissões existentes. Mudanças enquanto a confirmação está aberta invalidam a operação. Revogar interrompe a atividade quando o consumidor depende da permissão. Dados já transferidos permanecem sob controle dos destinos.
- As permissões do Windows e confirmações por operação continuam aplicáveis. O chat externo, por exemplo, exige revisão e confirmação por envio, mesmo com autorização da sessão.
- A suíte local de permissões e privacidade executou nove testes sem interface. A checagem de sintaxe do Desktop passou. Os testes Tk da confirmação foram incluídos na regressão remota. A execução local que abria janelas foi encerrada a pedido do responsável.
- A regressão hospedada confirmou o código de [1aaaf78](https://github.com/Kgasil/aeris/commit/1aaaf788803ecd2e9c2273b756ca7e0e50309f82). 669 testes descobertos, 665 passaram e quatro foram ignorados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46471799753)

Reverter o controle e os testes em conjunto. A autorização em lote é descartada ao encerrar a sessão.

## Painel de privacidade e guias do catálogo

- O painel resume acessos autorizados, itens da sessão e cofres desbloqueados. A visão geral mostra o alcance das ações e a aba Detalhes exibe o inventário técnico. As abas e os controles de máscara, cópias protegidas e salvamento automático continuam acessíveis no mesmo painel.
- O inventário indica presença de `external-ai.bin` por metadados locais. A consulta deixa o conteúdo fechado e distingue pontos de redirecionamento. A revogação em lote usa a mesma confirmação e checagem de revisão nas duas telas.
- Os 30 guias de Comunicação, Inteligência, Aprendizado, Negócios, Arquivos e Segurança foram ampliados em PT-BR. Com os 20 de M05, todos os 50 IDs do catálogo têm guia detalhado. Os guias descrevem pré-requisitos, operação, resultados e diagnóstico. Traduções completas e homologação por leitor de tela continuam abertas.
- A regressão local focal de exportação, guias, privacidade e permissões passou em 46 de 47 testes. O único ignorado exige privilégio de criação de link simbólico. A captura do painel usa dados fictícios e apenas a janela Aeris. [Painel de privacidade](../integration-evidence/redesign3-m07/painel-privacidade.png)
- A regressão hospedada confirmou [72255ef](https://github.com/Kgasil/aeris/commit/72255efa89a7b0b2b068120a5529b9ab4dd2512d). Foram descobertos 685 testes, 681 passaram e quatro foram ignorados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46509549329)

## Publicação de arquivo de backup

- A criação de backup e das cópias de recuperação escreve e sincroniza os bytes num arquivo temporário na própria pasta. Só então publica o nome definitivo de forma exclusiva. Se a operação falhar, remove o temporário. Se outro aplicativo criar o destino, preserva o arquivo concorrente.
- Dois testes reproduziram a publicação prematura e a perda de um destino concorrente com a implementação anterior. Após o ajuste, passaram. A regressão focal de backup, cofres e armazenamento em Windows aprovou 44 de 46 testes, com dois dependentes de outra plataforma ignorados. Os dados protegidos da suíte são fictícios. O ramo POSIX requer um sistema de arquivos com suporte a links físicos e ficou sem execução nativa nesta rodada.
- O ramo POSIX foi exercitado no Ubuntu hospedado com o código de [50b8a84](https://github.com/Kgasil/aeris/commit/50b8a84ecd80044e88aeeef7b5034a33d898dd08). A suíte focal de backup e transporte descobriu 27 testes. Passaram 26 e o teste exclusivo do Windows foi ignorado. A regressão hospedada do Windows aprovou 694 de 698 casos, com quatro ignorados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46561857925)

## Preferências e perfil anterior

- A janela de Aparência aplica as edições feitas nela às preferências vigentes. Salvar opacidade preserva um favorito alterado na Biblioteca enquanto Aparência estava aberta. O caso falhou antes do ajuste e passou depois. A suíte focal no Windows cliente aprovou 65 de 67 casos, com dois ignorados por restrições de plataforma ou privilégio.
- O Windows cliente criou um perfil fictício com o código exato de [64dceef](https://github.com/Kgasil/aeris/commit/64dceefcf9b7bf84d4f1f2a56bbcd33b084746fa) do Redesign 2.0. O Redesign 3.0 leu as 46 opções de módulos, os dez campos de aparência e itens de Checklist, Cofre e Favoritos no perfil com DPAPI. As leituras preservaram os bytes. Uma preferência visual regravada no 3.0 foi lida pelo 2.0.
- Voltar ao 2.0 depois de salvar prazos no Checklist requer a cópia anterior. O 2.0 rejeitou o item com prazo e abriu o snapshot anterior. O 3.0 restaurou o Checklist do backup de 2.0 com a conclusão registrada. Os ensaios usaram um perfil fictício em diretório temporário.
- A regressão hospedada de [f1b4e76](https://github.com/Kgasil/aeris/commit/f1b4e7678c4eeb30a2d84d467451571143e705aa) confirmou o caso de edição simultânea da aparência e dos favoritos. A suíte do Windows aprovou 696 de 700 testes, com quatro ignorados. [Workflow](https://github.com/Kgasil/aeris/actions/runs/46562947119)
