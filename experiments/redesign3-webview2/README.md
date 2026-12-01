# Experimento WebView2 · M01

O workflow inicia um host WinForms isolado e carrega uma página fictícia em memória. A única ação disponível pede um estado fixo ao host. Cada execução usa um perfil descartável e uma chave de sessão em memória. O código verifica a origem exata, a sessão e a estrutura da mensagem. O host não oferece acesso genérico a arquivos, comandos, credenciais ou serviços de rede.

A prova verifica rejeição de origem, sessão, ação, campo extra e mensagem inconsistente. O evento de navegação cancela a tentativa de sair da origem aprovada. O host intercepta os recursos pedidos pelo documento. As duas respostas autorizadas vêm de strings do próprio experimento. Não existe um servidor HTTP. A prova observa o foco no DOM e uma atualização de texto em uma região de status. [Segurança no WebView2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/security) · [SDK Microsoft 1.0.2903.40](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.2903.40)

O JSON registra o instante entre a entrada do host e a criação do runtime, além do tempo até a resposta visível, em três processos com perfis novos. Os conjuntos de trabalho são amostras pontuais e páginas compartilhadas podem aparecer em mais de um processo. O teste mantém o perfil novo em cada amostra. Cache do sistema e carregamento do CLR anterior à entrada do host ficam fora da métrica. O workflow retém somente os JSONs.

O ensaio não mede o aplicativo completo nem comprova fidelidade visual, foco com teclado físico, suporte de leitor de tela, tráfego do runtime fora do documento, compatibilidade do Windows cliente, integração ao empacotamento ou direitos de redistribuição. A origem privada do produto e o aplicativo Desktop não participam deste experimento.
