"""Expanded PT-BR guides for M05's first 20 tools."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Guide:
    when: str
    needs: str
    steps: str
    result: str
    troubleshooting: str


GUIDES = {
    'Hub': Guide(
        'Comece aqui para abrir uma ferramenta ou retomar a conversa.',
        'O Ollama é opcional e só é necessário para os recursos de IA local.',
        'Abra Início. Use um atalho ou entre em Ferramentas para procurar pelo nome ou pela categoria. Em Conversar, escreva um pedido antes de escolher como enviá-lo.',
        'A ferramenta abre no Desktop. Transferir um rascunho do Início para Conversar não envia o texto.',
        'Se uma tarefa estiver em andamento, conclua ou interrompa antes de transferir outro rascunho.'),
    'Spotlight': Guide(
        'Use quando quiser um atalho flutuante para ferramentas ativadas.',
        'Permita o ícone em Configurações e ative pelo menos uma ferramenta que queira acessar.',
        'Escolha posição, tamanho e opacidade. Confira a prévia e salve. Clique no ícone para abrir o painel e pressione Escape para fechar.',
        'O painel abre ferramentas já ativadas. Favoritar uma ferramenta não a ativa.',
        'Se o ícone estiver oculto nesta sessão, volte às configurações e verifique as opções de visibilidade.'),
    'Health': Guide(
        'Use para conferir o consumo do Aeris quando notar demora.',
        'Abra o diagnóstico com o Aeris em execução. As métricas dependem do sistema.',
        'Inicie uma medição e aguarde a leitura. Compare medições em momentos equivalentes, como antes e depois de abrir uma ferramenta.',
        'A janela mostra CPU, memória e módulos ativos do próprio Aeris. CPU de 100% representa um núcleo lógico.',
        'Uma métrica indisponível indica que o sistema não forneceu a leitura. Ela não é exibida como zero.'),
    'Backup': Guide(
        'Use antes de alterar preferências ou restaurar uma cópia protegida.',
        'Escolha uma pasta ou arquivo confiável. Dados protegidos por DPAPI dependem do perfil Windows original.',
        'Escolha o destino, autorize a exportação dos itens disponíveis e revise o resultado. Para restaurar, abra a cópia, confira os itens e confirme somente o selecionado.',
        'Gera um arquivo local com os itens suportados. Regras e rascunhos de sessão que não fazem parte dos itens exportáveis não entram na cópia.',
        'Se a restauração encontrar um cofre aberto, bloqueie-o antes de tentar de novo. Confirme o perfil Windows usado para criar a cópia.'),
    'Bridge': Guide(
        'Use para aplicar um fluxo local de texto já disponível.',
        'Ative o Bridge e os módulos envolvidos. Capture e Snippets pedem autorização de leitura se você selecionar essas fontes.',
        'Escolha a operação e a origem. Por exemplo, use Expand → Text em texto manual. Revise a prévia e confirme a gravação ou a cópia somente se quiser.',
        'O resultado aparece em memória. Cópia e gravação exigem permissões próprias. Um rascunho de e-mail fica no Aeris até você copiar.',
        'Se a origem estiver vazia ou bloqueada, selecione um registro salvo ou volte ao texto manual.'),
    'Focus': Guide(
        'Use para reservar um bloco de concentração ou de intervalo.',
        'Mantenha o Aeris em execução durante a contagem.',
        'Escolha um modo e a duração. Inicie, pause ou retome conforme precisar. Use uma sessão de 25 minutos como primeira medição.',
        'Registra conclusões na sessão. A próxima contagem começa somente por ação sua.',
        'Fechar a janela pausa uma sessão ainda ativa. Reabra o Focus e retome. O som opcional depende das configurações do sistema.'),
    'Workspace': Guide(
        'Use para separar atalhos de contextos como Estudos ou Trabalho.',
        'Escolha ferramentas do Aeris e, se precisar, URLs HTTP ou HTTPS.',
        'Crie um espaço e adicione as referências. Ative para usar sua seleção no acesso rápido. Para abrir um link, revise o endereço e confirme.',
        'As listas de atalhos vivem nesta sessão. O navegador pode acessar a rede ao abrir um link.',
        'Se uma ferramenta não aparecer no painel rápido, confira se ela foi ativada e incluída no espaço.'),
    'Checklist': Guide(
        'Use para planejar tarefas, com prioridade e prazo quando necessário.',
        'Crie uma lista no Checklist antes de adicionar tarefas diretamente ou pela conversa.',
        'Crie ou selecione uma lista. Informe título, prioridade e prazo em DD/MM/AAAA. Selecione uma tarefa para editar ou marcar como concluída.',
        'Os prazos ficam com as tarefas. Para preservar o conteúdo, use a opção de cópia protegida disponível na sessão.',
        'Se um pedido na conversa falhar, confira o nome exato da lista e a data. Prazo de tarefa não aciona lembrete por si só.'),
    'Reminder': Guide(
        'Use quando precisar de um aviso local enquanto o Aeris estiver aberto.',
        'Mantenha o aplicativo em execução. O relógio do Windows serve de referência.',
        'Escreva uma descrição e informe o prazo em minutos. Marque o aviso visual se quiser. Acompanhe estados ou reprograme um registro pendente.',
        'A lista distingue pendentes, vencidos e cancelados. O aviso visual público na tela é genérico.',
        'Se o computador suspender ou o relógio mudar, o horário efetivo pode variar. Abra a lista para verificar o estado.'),
    'Routine': Guide(
        'Use para repetir a mesma sequência curta de transformações locais.',
        'Ative Routine, Bridge e as ferramentas das operações selecionadas.',
        'Nomeie sua sequência, ordene as etapas e informe um texto de exemplo. Revise e confirme a execução. Confira o resultado final antes de copiar.',
        'A sequência fica na sessão. Textos e resultados não ficam gravados na definição da rotina.',
        'Se uma etapa só puder encerrar o fluxo, mova-a para o final e revise a ordem.'),
    'Vault': Guide(
        'Use para guardar notas protegidas no perfil Windows atual durante a avaliação.',
        'Windows com DPAPI e acesso ao perfil que criou o cofre. Use notas fictícias nesta versão.',
        'Abra o cofre, desbloqueie e crie uma nota de teste. Salve, confira o registro e bloqueie ao terminar.',
        'As notas salvas ficam protegidas pelo Windows e os rascunhos não salvos podem ser descartados.',
        'Se a conta mudou ou o arquivo estiver aberto em outra instância, verifique o perfil e feche o outro cofre.'),
    'Capture': Guide(
        'Use para anotar um trecho, uma ideia rápida ou um resultado revisado.',
        'Abra a ferramenta ou a aba Anotações e trabalhe com texto que você escolheu informar.',
        'Dê um título, escreva o conteúdo e salve. Para localizar de novo, volte à lista ou use uma pesquisa autorizada.',
        'Cria uma anotação na sessão. Pesquisar o conteúdo exige habilitação e autorização específicas.',
        'Se a lista não mudou, confira se o texto foi salvo na ferramenta. O editor de contexto pode conter só um rascunho.'),
    'Timeline': Guide(
        'Use para montar um histórico manual de eventos com datas.',
        'Informe data e hora no formato AAAA-MM-DD HH:MM e um título.',
        'Crie um evento, preencha horário e categoria e salve. Use as datas ou o filtro textual para encontrar registros.',
        'Lista as entradas em ordem cronológica inversa. A data reflete o que foi informado.',
        'Se a data for recusada, confira o formato e a ordem entre início e fim do filtro.'),
    'Ideas': Guide(
        'Use para guardar propostas e indicar em que estágio estão.',
        'Informe título e categoria. Descrição e mudança de estado podem ser feitas depois.',
        'Crie uma ideia, escolha uma categoria e salve. Use o filtro de estado para reencontrá-la e editar os próximos passos.',
        'Os registros ficam na sessão. Use uma cópia protegida explícita para preservar o que foi salvo.',
        'Se uma busca não mostrar o item, limpe o filtro de estado e confira a categoria gravada.'),
    'Bookmarks': Guide(
        'Use para guardar links e revisar o destino antes de abrir.',
        'Windows com DPAPI. Cadastre URLs HTTP ou HTTPS sem credenciais.',
        'Desbloqueie, adicione título e endereço e salve. Selecione um item, confira a URL e confirme a abertura.',
        'O registro fica protegido no perfil Windows. O navegador pode acessar a rede e reter histórico.',
        'Se um endereço for recusado, retire espaços e credenciais. A validação da URL não avalia a reputação do endereço.'),
    'Autofill': Guide(
        'Use para reutilizar um campo de um perfil fictício preparado antes.',
        'Windows com DPAPI. Use apenas nome, e-mail, telefone, organização e cargo de exemplo.',
        'Desbloqueie os perfis e salve um exemplo. Selecione um campo, confira a prévia e autorize e confirme a cópia.',
        'Um campo vai para a área de transferência. O preenchimento no destino fica a seu cargo.',
        'Se o botão não copiar, confira a seleção e a permissão. O histórico do Windows pode conservar o campo.'),
    'Clipboard': Guide(
        'Use para manter à mão textos que você escolheu capturar.',
        'Autorize separadamente ler ou escrever na área de transferência.',
        'Copie um texto de exemplo no Windows. No Aeris, capture por ação explícita e fixe os itens que quer reencontrar.',
        'A coleção fica em memória. O histórico do sistema é separado e pode reter textos copiados.',
        'Se a captura vier vazia, verifique se a área de transferência contém texto simples e confirme a permissão de leitura.'),
    'Snippets': Guide(
        'Use para reutilizar textos curtos como respostas, instruções ou assinaturas de exemplo.',
        'Crie pelo menos um trecho. A cópia exige autorização e confirmação.',
        'Adicione um título e um texto. Salve, encontre pela busca e revise o trecho antes de copiar.',
        'O trecho fica na sessão e a cópia vai para a área de transferência do Windows.',
        'Se não encontrar um trecho, confira o termo da busca ou se o texto foi salvo em Capture por engano.'),
    'Expand': Guide(
        'Use para substituir abreviações em um texto que você inseriu.',
        'Cadastre um código aceito pela ferramenta e seu texto de expansão.',
        'Crie uma regra, escreva ou cole uma entrada de exemplo e acione a expansão. Revise a prévia antes de copiar.',
        'Mostra um resultado de uma única passagem e mantém códigos desconhecidos como estão.',
        'Se um código não mudou, confira o prefixo e se ele forma uma palavra inteira na entrada.'),
    'Convert': Guide(
        'Use para converter quantidades, como metros em centímetros.',
        'Escolha unidades da mesma categoria e um valor numérico válido.',
        'Selecione Comprimento, informe metros como origem e centímetros como destino, digite 2 e clique Converter.',
        'O resultado desse exemplo é 200 cm. Inverter troca as unidades e você pode converter de novo.',
        'Se um valor for recusado, confira o separador decimal e os limites da categoria, como o zero absoluto em temperatura.'),
}
