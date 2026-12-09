# Redesign 3.0 — preparação final, 09/12/2026

Estado: preparação isolada, sem aceite de lançamento. Base 84143c5a7fe4d57650815b85d189f390760952dd. A versão 2.0 controlada permanece backup; nenhuma alteração nos binários ou releases. Não confundir resultados de fonte, candidatos anteriores e pacote final.

## Evidências preservadas externamente
Artefatos GitHub 15390315846, 15654535463, 15911488925, 15911991875, 15911998403, 15912008596, 15912495396 e 15261460820 baixados; SHA-256 de cada ZIP confrontado com os valores registrados e CRC verificado. Verificação local offline: 12 testes de evidências aprovados, não testes do aplicativo. Regressão histórica 710/714 (4 ignorados) e 51/51 fluxos em 803dcff; M02 65 testes aprovados; catálogo 50 no checkpoint M01. 17 avisos do candidato 2.0 reconciliados com inventário; duas DLLs Microsoft correspondem ao relatório de fonte assinado histórico. Defender ordinário inconclusivo; diagnóstico e ClamAV históricos limitados ao 2.0. DNS em 02/12 anunciou versão 28199, sem scan novo.

## Preparação
- Receita isolada sem criação de release, contents:read e ramo futuro aeris-redesign3-controlled-build; nenhum disparo autorizado. Apenas evidências, não binários, são enviados pelo workflow. 
- build.ps1 e validate-windows.ps1 passam a exigir também --self-test-redesign-3, incluindo executável e instalado. Mudanças ainda não executadas em Windows.
- NÃO ativar a receita antes de: reconciliar todas as referências de versão (a fonte e termos ainda dizem 1.1.0rc1), revisar licença/termos e condição Microsoft especificamente para o candidato, decidir retenção privada dos binários exatos sem upload público, confirmar armazenamento gratuito e receber atestações explícitas do responsável. Não reutilizar validation/candidate-authorization.json antigo. A aprovação de código-fonte não implica autorização de build.
- Manter nove gates e 90/100 sem atribuição fictícia. Repetir verificação ordinária Defender e ClamAV com definições atuais, inventário, testes cliente Windows 10/11, dispositivos reais, migração, acessibilidade e aceite. O workflow diagnóstico é somente evidência auxiliar; não libera publicação.
- Revisar Inno Setup na versão realmente usada e o contexto comercial; não contratar. Licenças PyInstaller, CPython, componentes embutidos e dependências opcionais precisam reconciliar com os bytes novos. Não alterar main ou releases sem aceite.

Sem build, nova release ou ativação de integração nesta rodada. Próxima etapa: harmonizar a identidade RC 3.0 e receita completa de retenção privada, preparar revisão humana e autorização específica.