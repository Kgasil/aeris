# Preparação para M11 — site institucional

Estado em 30/11/2026: prévia estática em `site/institutional/` na branch de desenvolvimento. O site GitHub Pages ativo continua nas páginas publicadas de `main`. A aplicação Web privada planejada para M09–M10 exige infraestrutura à parte.

## Evidências

- Fonte publicada de referência em [main b460bbf](https://github.com/Kgasil/aeris/tree/b460bbf42ad2e061394a4ce471a89149216b4b95). As páginas institucional, espanhola, Web Lab, status e prévia da extensão retornaram HTTP 200 no inventário. A prévia mantém o símbolo oficial do Aeris como recurso local e os seis destinos do ecossistema GRAAL.
- Seções em PT-BR, EN e ES para Desktop, disponibilidade, instalação, modelos, roadmap e suporte. Links preservados para Web Lab, condições de distribuição, extensão, política de segurança e código. Os pontos `#inicio`, `#produto`, `#ferramentas`, `#principios`, `#instalacao`, `#desktop-history` e `#roadmap` estão presentes na prévia.
- O formulário de relato só prepara texto no navegador. A prévia mostra o conteúdo literal, invalida a revisão após edição e exige clique para copiar. O link para a issue pública não contém o rascunho. A política de conteúdo impede formulários remotos e conexões em segundo plano.
- Validação de fonte verificou IDs únicos, âncoras internas, rótulos, três idiomas, recursos locais e política de conteúdo. O teste da lógica JavaScript com DOM simulado verificou troca de idioma, revisão, cópia explícita e descarte de prévia. A abertura automatizada em navegador foi recusada na etapa de autorização. Responsividade renderizada, contraste e navegação assistiva estão pendentes.
- GitHub Actions confirmou a árvore exata de [eba6197](https://github.com/Kgasil/aeris/commit/eba6197799b42b442bc066cec764be83b8938f28). O job verificou 27 IDs, 74 chaves de interface, três idiomas e os fluxos JavaScript simulados. [Workflow de fonte](https://github.com/Kgasil/aeris/actions/runs/46471946846)

## Próximas validações e reversão

Antes de promover a prévia, revisar visualmente em celular e desktop, percorrer por teclado e leitor de tela, auditar redirecionamentos e links antigos de distribuição e aprovar o texto público. O site atual tem páginas próprias de demonstração, extensão e distribuição que exigem um mapa de migração. Qualquer link de login depende do serviço privado autenticado aprovado.

Para reverter a prévia, reverter apenas o commit da preparação institucional. Não há etapa de deploy ou alteração de configuração de GitHub Pages neste incremento.
