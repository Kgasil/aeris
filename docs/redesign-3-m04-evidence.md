# M04 — Voz e áudio

Estado em 30/11/2026: incremento de código-fonte e validação parcial do Windows. Ditado físico, reprodução audível e roteamento por dispositivo ainda precisam de homologação.

## Implementação

- A conversa oferece escolha de idioma para ditado e leitura em PT-BR, EN-US e ES-ES, volume da leitura e diagnóstico manual dos recursos de fala instalados. A escolha vale para a sessão. A captura e a reprodução exigem as permissões já existentes.
- O diagnóstico consulta o Windows Core Audio para listar entradas e saídas ativas e marcar os padrões de uso geral. Os identificadores internos são usados apenas para distinguir dispositivos com nomes iguais. Dados de dispositivo ficam na janela, sem persistência. As configurações de som do Windows podem ser abertas pelo usuário para trocar os padrões e o diagnóstico pode ser atualizado depois.
- O motor System.Speech mantém captação e reprodução no dispositivo padrão do Windows. A lista mostra um retrato pontual, sem eventos automáticos de reconexão, escolha de endpoint por operação ou garantias de que o padrão de comunicação seja igual ao de uso geral. O diagnóstico não abre fluxos de áudio. A falta do reconhecedor ou da voz exata orienta para diagnóstico ou texto.

## Evidências

- Windows x64 build 26200, Python 3.13.5. Core Audio retornou duas entradas e três saídas ativas, com exatamente um padrão de uso geral por direção. Nomes e identificadores omitidos do registro. Nenhuma captação ou reprodução foi realizada.
- A consulta read-only de System.Speech informou ausência dos três reconhecedores. PT-BR e EN-US tinham síntese disponível. ES-ES não tinha síntese. Uma variante da execução com saída nula sintetizou frases fictícias em PT-BR e EN-US e retornou código 9 para ES-ES, conforme esperado.
- Quatro scripts passaram na análise sintática nativa do PowerShell, sem execução nessa checagem. `test_voice*.py` aprovou 17/17 em Windows. `test_audio_endpoints.py` aprovou 6/6, incluindo enumeração nativa e diagnóstico visual com os dados sintéticos de entrada, saída e padrão.
- Na cópia isolada da integração, os três novos casos Experience passaram, cobrindo autorização, propagação de idioma e volume e parada quando o worker não pode iniciar. O caso prévio de painel de tela oscilou uma vez sob a suíte completa ao cancelar um timer ausente. Passou em nova execução isolada sem mudança de código. O primeiro ciclo completo antes do teste adicional tinha aprovado 24/24.
- A revisão de janela nativa encontrou corte dos botões a 500 px de altura. A largura e altura mínimas foram ajustadas e o controle de volume passou a usar o tema do Desktop. Na captura, os nomes dos dispositivos e o diagnóstico são simulados. [Configuração de voz e áudio](../integration-evidence/redesign3-m04/m04-voz-audio-simulado.png)
- A suíte focal final no Windows cliente descobriu 68 testes. Passaram 67 e um foi ignorado por indisponibilidade de privilégio para criar links simbólicos. Inclui experiência, shell, voz, endpoints e regressão do fluxo M02.
- Regressão hospedada do código exato de [0e4e912](https://github.com/Kgasil/aeris/commit/0e4e91246e81fa1529956f7a19baf4f0bb33e88e). 645 testes descobertos, 641 passaram e quatro foram ignorados. [Workflow de fonte](https://github.com/Kgasil/aeris/actions/runs/46458461528)

## Pendências e reversão

- Teste com microfone e fones reais após confirmar reconhecedores no Windows cliente. Validar reconexão e mudança de padrão durante a sessão, volumes e reprodução audível, interrupção entre fases, alternativas locais de reconhecimento se o Windows continuar sem reconhecedor.
- Reverter em conjunto o encaixe em Experience, a janela de preferências e o diagnóstico de endpoints. A implementação usa apenas preferências de sessão e APIs de leitura do Windows.

## Teste de saída de áudio

- **Voz e áudio → Testar saída de áudio** pede a autorização de reprodução quando ainda não concedida. Usa o idioma e o volume que estão na janela e reproduz uma frase de exemplo pela saída padrão do Windows. Aplicar continua sendo uma ação separada. O teste pode ser interrompido pelo botão, pela revogação ou ao fechar a janela.
- A consulta real de Windows cliente voltou a identificar duas entradas e três saídas. System.Speech informou vozes PT-BR e EN-US e ausência de voz ES-ES e dos três reconhecedores. Nenhum fluxo de microfone ou reprodução audível foi aberto na checagem.
- Na regressão focal, os 54 testes passaram em Windows, incluindo garantia de autorização, parâmetros sem alterar as preferências, encerramento do processo e comportamento da janela com síntese simulada. A confirmação de que a frase é audível requer teste físico. A troca de dispositivo continua nas configurações do Windows. [Captura da janela](../integration-evidence/redesign3-m04/teste-saida-audio.png)
- A regressão hospedada de [c67fe09](https://github.com/Kgasil/aeris/commit/c67fe09d884d80f03fc72ee56b45c474f74120a4) descobriu 688 testes. 684 passaram e quatro foram ignorados. [Workflow de regressão](https://github.com/Kgasil/aeris/actions/runs/46510341528)

## Diagnóstico de reconexão e padrões do Windows

- **Atualizar diagnóstico** mostra separadamente os padrões de uso geral e de chamadas. Também cruza os dispositivos ativos com a voz e o reconhecedor do idioma selecionado. A atualização após trocar ou reconectar um dispositivo consulta um novo retrato, por ação do usuário.
- O ensaio de leitura no Windows cliente detectou uma entrada padrão nos dois papéis e duas saídas com papéis padrão em dispositivos distintos. O diagnóstico de fala continuou sem reconhecedor nos três idiomas e encontrou síntese em PT-BR e EN-US. Nomes e identificadores foram omitidos. A consulta dispensou captação e reprodução.
- Passaram 23 testes focais sem interface, incluindo enumeração nativa de endpoints e vozes. A escolha por operação, captação e reprodução audível continuam pendentes. [Papéis dos endpoints do Windows](https://learn.microsoft.com/en-us/windows/win32/api/mmdeviceapi/ne-mmdeviceapi-erole) · [Entrada padrão do System.Speech](https://learn.microsoft.com/en-us/dotnet/api/system.speech.recognition.speechrecognitionengine.setinputtodefaultaudiodevice?view=netframework-4.8.1)
- Em [8a819f7](https://github.com/Kgasil/aeris/commit/8a819f716f8a832357559689e17d5a52f3de64b0), o teste gráfico hospedado confirmou dois retratos fictícios de conexão, a atualização de requisitos por idioma e a preservação das preferências até **Aplicar**. O arquivo `m04-diagnostico-de-audio-simulado.png` mostra o painel com entradas e saídas fictícias. [Regressão](https://github.com/Kgasil/aeris/actions/runs/46634642310) · [Captura](https://github.com/Kgasil/aeris/actions/runs/46634642441/artifacts/15481535544)
