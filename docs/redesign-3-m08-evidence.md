# M08 — Ajuda e feedback no Desktop

Estado em 30/11/2026: incremento de código-fonte. A homologação de usabilidade, as traduções completas do Desktop e a revisão de cada ferramenta continuam em aberto.

- **Configurações → Ajuda e feedback** separa área, rascunho e prévia. O usuário revisa e remove dados privados manualmente. Alterar o rascunho invalida a prévia anterior.
- A ação **Abrir issue pública** exige confirmação e abre o endereço fixo no GitHub sem incluir o rascunho. O usuário pode copiar o que revisou manualmente. A política oficial de segurança está disponível por ação explícita. O Aeris não coleta logs nem envia o relato.
- Fechar a janela ou limpar a sessão descarta o rascunho. As operações não criam arquivo nem alteram o clipboard por conta própria. O editor e a prévia aceitam navegação por teclado.
- A validação local executou apenas o teste de conteúdo sem interface e a verificação de sintaxe. O teste Tk de confirmação, invalidação e endereço fixo foi incluído na regressão hospedada. A revisão visual permanece pendente.
- A regressão hospedada confirmou o código de [b39ee36](https://github.com/Kgasil/aeris/commit/b39ee361b54d86099286559fdcfd2c5296331fef). 671 testes descobertos, 667 passaram e quatro foram ignorados. [Workflow do Desktop](https://github.com/Kgasil/aeris/actions/runs/46472214198)

Reverter a janela, o acesso em Configurações e a integração com a limpeza de sessão como unidade.

## Guias das ferramentas

- Em **Ferramentas → Como usar**, o seletor abre os 50 guias em português do Brasil, inglês ou espanhol. A escolha vale enquanto a biblioteca está aberta. Cada guia cobre finalidade, requisitos, operação, resultado e diagnóstico. Os nomes de controles citados acompanham o que está nas telas atuais.
- A checagem local sem interface aprovou 13 testes de catálogo, busca e conteúdo dos guias. A cobertura inclui correspondência dos IDs nos três idiomas e as cinco seções de cada guia. A localização das demais telas e a homologação de usabilidade permanecem em aberto.
- A regressão hospedada confirmou a versão exata de [f1b4e76](https://github.com/Kgasil/aeris/commit/f1b4e7678c4eeb30a2d84d467451571143e705aa). O teste gráfico abriu o guia, percorreu inglês e espanhol e conferiu a escolha ao reabrir. Ao todo, passaram 696 de 700 testes, com quatro ignorados. Os 51 roteiros do Desktop passaram. [Regressão](https://github.com/Kgasil/aeris/actions/runs/46562947119) · [Roteiros do Desktop](https://github.com/Kgasil/aeris/actions/runs/46562946983)
- O runner hospedado gerou a captura do guia de Checklist em PT-BR com perfil temporário. O arquivo `m08-guia-checklist.png` está no artefato com retenção de 14 dias. [Captura](https://github.com/Kgasil/aeris/actions/runs/46562947009/artifacts/15446806641)
