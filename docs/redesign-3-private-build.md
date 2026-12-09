# Preparação controlada 3.0.0rc1 — NÃO ATIVADA

A versão técnica candidata é 3.0.0rc1. O Redesign 2.0 e o histórico público são intocados. AppId, diretórios, schema de dados e código das ferramentas continuam iguais. Novo texto de termos exige novo aceite pelo hash; instalação silenciosa exige RC1-3.0-TERMS1. Migração e rollback reais ainda precisam de teste.

## Fluxo privado e custo zero
O workflow controlado só pode executar em repositório privado no ramo aeris-redesign3-controlled-build, em commit de autorização exclusivo e vinculado ao pai. O registro esquema 2 contém apenas recusas iniciais; não reutilizar atestações do candidato antigo. Antes de copiar código ou iniciar CI: obter autorização do titular para repositório privado, verificar pessoas/apps com acesso, confirmar franquia gratuita de minutos e armazenamento, bloquear gastos e revisar licença do compilador, Microsoft e termos. Nenhum destino privado foi escolhido ou criado nesta rodada. Não mudar visibilidade do repositório público original. Não ativar se faltar condição.

Se todas as condições forem atendidas, a receita retém os dois binários exatos em artefato privado de quarentena por sete dias, após inventário, verificação de hash e gate de retenção. Baixar imediatamente, validar hashes e guardar em armazenamento privado autorizado fora de Git. Evidência diagnóstica do Defender permite somente quarentena, jamais publicação. O gate de lançamento exige revisão independente e as nove condições existentes. Não há criação de release ou upload público. A receita ainda precisa de teste real em Windows e validação de quotas.

## Licenças
PyInstaller: exceção de empacotamento, https://www.pyinstaller.org/en/stable/license.html. Inno Setup: fornecedor solicita licença comercial quando há benefício comercial, https://jrsoftware.org/inno-setup/purchase; gratuidade do aplicativo não resolve o contexto de uso. Conferir LICENSE.TXT da versão efetivamente instalada. Microsoft: confirmar elegibilidade e termos de redistribuição específicos, https://visualstudio.microsoft.com/license-terms/; reconciliar DLLs com novo inventário. Manter avisos de terceiros e verificar os bytes finais. Nenhuma conclusão jurídica ou compra.

## Evidências
Base anterior 0788c78b4e3d11d27beb77a1dfc8520cc7b9cac3; oito ZIPs preservados no backup anterior. 710/714 regressão histórica, 51/51 roteiros históricos; não são testes do novo candidato. Nove gates pendentes, qualidade 90/100 não avaliada. Nenhuma compilação ou publicação autorizada.
