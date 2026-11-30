# Prévia institucional do Aeris

Abra `institutional/index.html` por um servidor estático local. A prévia não tem servidor de aplicação, autenticação, instalador ou dependências de rede para carregar a interface.

```powershell
python -m http.server 8764 --bind 127.0.0.1 --directory institutional
```

Use `http://127.0.0.1:8764/` em um navegador. `?lang=en` e `?lang=es` abrem os idiomas correspondentes. A revisão de feedback usa o texto da página. Copiar e abrir o GitHub são ações independentes.

```powershell
python check_institutional.py
node check_institutional.mjs
```

O primeiro comando verifica a estrutura, as referências, os recursos locais, as traduções e as restrições de rede. O segundo testa o código da interface com objetos simulados de DOM e clipboard. A revisão visual e de acessibilidade no navegador continua necessária.
