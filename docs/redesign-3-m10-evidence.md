# M10 — Interface privada do Aeris Web

Em 03/12/2026, o responsável autorizou iniciar a interface Web pelo HTML aprovado. A referência local conferida tem SHA-256 `c943bfd7eae723784207cf04cb8532666f70f7a2add3602499c65da936525c20`. O código e as imagens de teste da aplicação ficam no repositório privado autorizado.

## Início e biblioteca

- A versão compilada reproduz a paleta nas duas aparências, os dois grupos do menu e os pontos de quebra do protótipo. Início e Biblioteca estão navegáveis, com busca, filtros, favoritos temporários e detalhes para as 50 ferramentas organizadas em 10 categorias. Os controles de funcionalidades que ainda estão em desenvolvimento aparecem indisponíveis. Os avisos de homologação identificam a versão privada.
- No CI privado, os 11 casos de autorização passaram na fonte e no pacote. O Chromium cobriu as larguras 1366, 901, 900, 581, 580 e 360 px, a rolagem horizontal, o centramento do editor, o modo recolhido, os dois temas, busca, favoritos, diálogos e o atalho de teclado para o conteúdo. O ensaio também confirmou ausência de erros de página, requisições externas e armazenamento Web pela interface. As capturas de 1366 × 820 e 360 × 820 vêm desse ensaio com identidade fictícia.
- O módulo compilado local teve o mesmo SHA-256 do CI privado, `c1026b1388531c799bc651a795ce800f299c6bd2a2e433e8ddc90372c1c3d47c`. A revisão foi ativada no Worker de homologação com os bindings de origem, audiência e papéis verificados. A sessão com MFA abriu o Início e a Biblioteca e exibiu 50 cartões. Cinco GETs sem cookies, cobrindo HTML, CSS, JavaScript e as APIs de sessão e administração, retornaram HTTP 302 para o Access.
- Continuam abertas a integração das outras telas e a execução das ferramentas, além da comparação visual completa do protótipo nos navegadores-alvo. As pendências de identidade adicional, expiração e logs de acesso estão registradas em [M09](redesign-3-m09-evidence.md).

## Anotações e Tarefas

- Anotações permite criar, reabrir e editar notas. Uma nota pode preencher o campo de Tarefas para revisão antes de adicionar. Tarefas permite adicionar, concluir, reabrir e excluir itens, com contadores atualizados. Notas, rascunhos e tarefas são mantidos em memória enquanto a aba estiver aberta.
- O CI privado confirmou navegação por teclado, limites dos campos, exibição literal de texto parecido com HTML, revisão antes de adicionar e descarte de dados após recarregar. Os 11 testes de autorização voltaram a passar na fonte e no pacote. O pacote de simulação local e o do CI coincidiram com SHA-256 `501a5a4cb3b45865fad35cbb857456d8083c860b61a563f11e18ed2d721af83c`.
- Com a sessão autorizada, as duas telas abriram no Worker privado após a implantação da revisão. Os bindings existentes de origem, audiência e papéis foram conferidos antes da ativação.
