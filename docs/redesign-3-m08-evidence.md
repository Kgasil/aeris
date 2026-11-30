# M08 — Ajuda e feedback no Desktop

Estado em 30/11/2026: incremento de código-fonte. A homologação de usabilidade, as traduções completas do Desktop e a revisão de cada ferramenta continuam em aberto.

- **Configurações → Ajuda e feedback** separa área, rascunho e prévia. O usuário revisa e remove dados privados manualmente. Alterar o rascunho invalida a prévia anterior.
- A ação **Abrir issue pública** exige confirmação e abre o endereço fixo no GitHub sem incluir o rascunho. O usuário pode copiar o que revisou manualmente. A política oficial de segurança está disponível por ação explícita. O Aeris não coleta logs nem envia o relato.
- Fechar a janela ou limpar a sessão descarta o rascunho. As operações não criam arquivo nem alteram o clipboard por conta própria. O editor e a prévia aceitam navegação por teclado.
- A validação local executou apenas o teste de conteúdo sem interface e a verificação de sintaxe. O teste Tk de confirmação, invalidação e endereço fixo foi incluído na regressão hospedada. A revisão visual permanece pendente.

Reverter a janela, o acesso em Configurações e a integração com a limpeza de sessão como unidade.
