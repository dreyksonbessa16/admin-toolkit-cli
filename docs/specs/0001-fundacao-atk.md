# Spec: Fundação do Admin Toolkit CLI (ATK)

## Declaração do Problema

O usuário precisa de uma ferramenta de linha de comando para administração e manutenção de servidores Linux, mas o projeto ainda não possui uma base funcional. Não há ponto de entrada único, não há separação entre interface e núcleo funcional, não há sistema de logs, não há validação de pré-requisitos e não há interface de terminal interativa. Como resultado, não é possível iniciar a aplicação, exibir ajuda ou versão, nem validar se o ambiente atende aos requisitos mínimos antes de executar operações.

## Solução

Implementar a fundação do Admin Toolkit CLI (ATK), estabelecendo um único ponto de entrada (`./atk`), um núcleo funcional em Bash, uma interface de terminal interativa (TUI) em Python com Textual, um sistema centralizado de logs em JSONL, validação de pré-requisitos antes da inicialização e um timeout de inatividade para a TUI.

## Histórias de Usuário

1. Como um administrador de sistemas, quero iniciar a aplicação executando `./atk`, para que eu possa acessar a interface de administração do servidor.
2. Como um usuário, quero executar `./atk --help`, para que eu possa entender como usar a ferramenta sem precisar instalar dependências adicionais.
3. Como um usuário, quero executar `./atk --version`, para que eu possa saber qual versão do ATK está instalada.
4. Como um usuário, quero fornecer um argumento não reconhecido, para que eu receba uma mensagem de erro clara e orientação de uso.
5. Como um administrador, quero que o sistema valide os pré-requisitos antes de iniciar a TUI, para que eu saiba exatamente o que falta no ambiente.
6. Como um usuário, quero que, quando um pré-requisito estiver ausente ou incompatível, o sistema informe como instalá-lo ou corrigi-lo, para que eu possa resolver o problema rapidamente.
7. Como um administrador, quero que a interface seja uma TUI interativa desenvolvida em Python com Textual, para que eu possa navegar facilmente pelo terminal.
8. Como um usuário, quero navegar pela TUI usando as setas do teclado, para que eu possa mover entre as opções da interface.
9. Como um usuário, quero pressionar Enter para selecionar ou confirmar uma ação, para que eu possa executar operações na interface.
10. Como um usuário, quero pressionar Esc para voltar ou cancelar uma ação, para que eu possa desistir de uma operação iniciada.
11. Como um usuário, quero pressionar Q para sair da aplicação, para que eu possa encerrar a sessão rapidamente.
12. Como um usuário, quero usar Tab para alternar entre áreas de interação, para que eu possa navegar eficientemente pela interface.
13. Como um usuário, quero usar Ctrl+C para encerrar a aplicação de forma controlada, para que eu possa sair a qualquer momento.
14. Como um administrador, quero que a TUI tenha um tema escuro com acentos em verde e turquesa, para que a interface seja agradável de usar em ambientes com pouca luz.
15. Como um usuário, quero que a interface se adapte ao tamanho do terminal, para que eu possa usá-la em diferentes dimensões de tela.
16. Como um administrador, quero que a primeira tela exiba a identificação da aplicação, para que eu saiba qual ferramenta estou usando.
17. Como um administrador, quero que o sistema de logs registre eventos em JSONL, para que eu possa analisar o histórico de operações de forma estruturada.
18. Como um administrador, quero que cada sessão da TUI gere um arquivo de log exclusivo, para que eu possa rastrear operações por sessão.
19. Como um administrador, quero que cada execução independente de linha de comando gere seu próprio arquivo de log, para que eu possa distinguir execuções simultâneas.
20. Como um administrador, quero que os logs não registrem senhas, tokens, chaves privadas ou credenciais, para que informações sensíveis não fiquem expostas.
21. Como um administrador, quero que o timeout de inatividade encerre a sessão da TUI após 15 minutos sem interação real, para que sessões abandonadas não fiquem abertas.
22. Como um usuário, quero receber um aviso 1 minuto antes do encerramento por inatividade, para que eu possa salvar meu trabalho ou estender a sessão.
23. Como um usuário, quero que apenas interações reais reiniciem o contador de inatividade, para que atualizações automáticas, animações e mensagens de status não interfiram no controle de timeout.
24. Como um desenvolvedor, quero que o núcleo funcional seja implementado em Bash, para que as operações administrativas sejam reutilizáveis tanto pelo CLI quanto pela TUI.
25. Como um desenvolvedor, quero que a TUI chame scripts Bash por subprocessos, para que a separação entre interface e núcleo seja respeitada.
26. Como um desenvolvedor, quero que os argumentos sejam transmitidos de forma segura entre Python e Bash, para que caracteres especiais e espaços não causem falhas.
27. Como um desenvolvedor, quero que o identificador de sessão seja propagado entre Bash e Python, para que os logs sejam rastreáveis.
28. Como um desenvolvedor, quero que os testes Bash usem Bats, para que eu possa validar scripts de forma automatizada.
29. Como um desenvolvedor, quero que os testes Python usem pytest, para que eu possa validar a interface e a integração.
30. Como um desenvolvedor, quero que os testes da TUI usem Textual Pilot, para que eu possa validar navegação e interações da interface.
31. Como um administrador, quero que `--help` e `--version` funcionem sem depender do logger ou de dependências Python, para que eu possa usar esses comandos mesmo em ambientes mínimos.
32. Como um administrador, quero que a versão seja armazenada em um único arquivo de origem, para que seja fácil de manter e automatizar releases.
33. Como um desenvolvedor, quero que a detecção de ferramentas disponíveis seja dinâmica, baseada em um arquivo central de ferramentas, para que a interface precise de poucos ajustes quando o ambiente mudar.
34. Como um usuário, quero que o encerramento da TUI não tente restaurar o terminal, pois posso abrir uma nova sessão, para que o encerramento seja simples e previsível.

## Decisões de Implementação

- Ponto de entrada único na raiz do projeto (`./atk`), implementado em Bash.
- Versão armazenada em um único arquivo de origem na raiz, lido pelo Bash para `--version` e disponibilizado à TUI e aos logs.
- Núcleo funcional em Bash, responsável por operações administrativas, regras de negócio, validações e utilitários.
- Interface em Python com Textual, responsável exclusivamente por renderização, navegação por teclado, telas e componentes visuais; não implementa regras de negócio.
- Integração entre Python e Bash via subprocessos, com argumentos transmitidos como array e recebidos no Bash com `"$@"` (nunca `$*` ou concatenação de strings).
- Propagação da sessão entre Bash e Python via variáveis de ambiente (`ATK_SESSION_ID`, `ATK_LOG_FILE`, `ATK_EXECUTION_MODE`); uma sessão TUI mantém o mesmo identificador durante toda sua execução.
- Sistema de logs centralizado em JSONL (um objeto JSON por linha), serializado com `jq` a partir do Bash para garantir escape correto; nunca registra credenciais; sanitiza argumentos sensíveis.
- Validação de pré-requisitos centralizada antes da inicialização da TUI; quando um pré-requisito estiver ausente ou incompatível (python3, versão do Python, dependências, venv, `jq`, permissões), o sistema exibe mensagem objetiva informando como instalá-lo ou corrigi-lo.
- Detecção dinâmica de ferramentas disponíveis, com um arquivo central listando as ferramentas, evitando retrabalho na interface quando o ambiente mudar.
- Diretórios de logs (`logs/ui/` e `logs/cli/`) criados pelo bootstrap/logger com permissões 700 para diretórios e 600 para arquivos; não gerar logs para `--help` nem `--version`.
- Timeout de inatividade da TUI: 15 minutos padrão, aviso 1 minuto antes, contador reinicia apenas com interações reais do usuário (teclado, mouse, seleções), não com atualizações automáticas, animações ou mensagens de status.
- Nenhuma restauração de terminal ao encerrar a TUI; se o usuário fechar, abre uma nova sessão.
- Nenhum comando de ferramenta administrativa implementado nesta entrega.

## Decisões de Teste

- Um bom teste valida apenas comportamento externo, não detalhes de implementação.
- Testes do núcleo Bash: Bats (bootstrap, dispatcher, logger, validação, utilitários, códigos de saída, criação de diretórios de logs, permissões).
- Testes da interface Python: pytest (inicialização, componentes, integração com Bash, propagação de variáveis de ambiente, tratamento de erros, timeout).
- Testes da TUI: Textual Pilot (navegação por teclado, atalhos, abertura e encerramento, interações, timeout de inatividade).
- Os testes devem ser reproduzíveis e documentados; dependências de desenvolvimento (Bats, pytest, Textual) estão separadas das dependências de execução e são instaladas explicitamente pelo desenvolvedor.
- O `./atk` nunca instala dependências automaticamente.

## Fora de Escopo

- Funcionalidades administrativas (gerenciamento de firewall, SSH, VPN, Docker, monitoramento, serviços, atualizações do servidor).
- Banco de dados, backend, frontend web.
- Autenticação, agentes remotos.
- Instalação automática de dependências durante a execução do `./atk`.
- Restauração de terminal após encerramento da TUI.
- Comandos de ferramentas ainda não implementados.

## Notas Adicionais

- Esta spec respeita os ADRs existentes em `docs/adr/` (separação Bash/Python, sistema de logs JSONL, ponto de entrada único, timeout de inatividade, integração Bash/Python, frameworks de testes).
- O vocabulário de domínio segue o `GLOSSARY.md` (ATK, ponto de entrada, núcleo, interface/TUI, dispatcher, logger, sessão, session ID, JSONL, sanitização, `jq`, `VERSION`, `ATK_SESSION_ID`, `ATK_LOG_FILE`, `ATK_EXECUTION_MODE`, Bats, pytest, Textual Pilot).
- O issue tracker deste projeto é Trello via servidor MCP; esta spec deve ser publicada como um card no quadro do Trello com a label de triagem `ready-for-agent`.
