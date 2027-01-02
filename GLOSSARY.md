# Glossário — Admin Toolkit CLI (ATK)

Vocabulário de domínio usado na documentação, issues, ADRs e código deste projeto.

## Conceitos

| Termo | Definição |
|-------|-----------|
| **ATK** | Admin Toolkit. Nome curto da ferramenta de linha de comando para administração e manutenção de servidores Linux. |
| **Ponto de entrada** | Arquivo executável `./atk` na raiz do repositório. Única interface pública da aplicação. Encaminha para a TUI ou exibe ajuda/versão. |
| **Núcleo** | Camada funcional implementada em Bash. Responsável por operações administrativas, regras de negócio, validações e utilitários. |
| **Interface** / **TUI** | Camada de apresentação implementada em Python com Textual. Responsável exclusivamente por renderização, navegação por teclado, telas e componentes visuais. Não implementa regras de negócio. |
| **Dispatcher** | Componente do núcleo (`dispatcher.sh`) que encaminha comandos para os respectivos scripts ou operações do Bash. |
| **Ferramenta administrativa** | Script Bash de operação ou consulta entrega a entrega, localizado em `src/ferramentas/` (ex.: `visao-geral.sh`). Distinto de `src/core/ferramentas.sh`, que lista os pré-requisitos externos do ambiente. |
| **Logger** | Sistema centralizado de logs (`logger.sh`). Grava eventos estruturados em JSONL, um por linha. |
| **Sessão TUI** | Um único arquivo de log gerado a cada inicialização da interface. Todas as operações da sessão usam o mesmo identificador de sessão. |
| **Execução CLI** | Cada execução independente de linha de comando gera seu próprio arquivo de log, com identificador que permite distinguir execuções simultâneas. |
| **Session ID** | Identificador único de sessão, propagado entre Bash e Python para rastreabilidade de logs. |
| **Pré-requisito** | Condição de ambiente que deve ser validada antes da inicialização (interpretador python3, versão do Python, dependências, venv, permissões). |
| **Timeout de inatividade** | Controle que encerra a sessão TUI após 15 minutos sem interação real do usuário, com aviso 1 minuto antes. |
| **Subprocesso** | Mecanismo pelo qual a TUI Python chama scripts Bash, transmitindo argumentos de forma segura e tratando códigos de saída. |
| **JSONL** | Formato de log em que cada linha é um objeto JSON independente, representando um evento. |
| **Sanitização** | Remoção ou mascaramento de dados sensíveis (senhas, tokens, chaves privadas) antes de gravar em log. |
| **`jq`** | Serializador JSON utilizado pelo logger em Bash para garantir JSON válido e escape correto. É um pré-requisito do núcleo de logging. |
| **`VERSION`** | Arquivo na raiz do projeto contendo a versão do ATK (ex.: `0.1.0`), lido pelo Bash para `--version` e disponibilizado à TUI e aos logs. |
| **`ATK_SESSION_ID`** | Variável de ambiente que propaga o identificador de sessão entre Bash e Python. |
| **`ATK_LOG_FILE`** | Variável de ambiente que propaga o caminho do arquivo de log da sessão entre Bash e Python. |
| **`ATK_EXECUTION_MODE`** | Variável de ambiente que indica o modo de execução (`tui` ou `cli`). |
| **Bats** | Framework de testes para scripts Bash (bootstrap, dispatcher, logger, utilitários, códigos de saída). |
| **pytest** | Framework de testes para Python (inicialização, componentes, integração, tratamento de erros, timeout). |
| **Textual Pilot** | Ferramenta de teste da interface Textual (navegação, atalhos, abertura/encerramento, interações, timeout). |

## Regras de uso

- Use os termos acima exatamente como definidos. Não crie sinônimos (ex.: não use "CLI tool" para se referir ao ATK; não use "shell" para se referir ao Núcleo quando o termo correto é Bash).
- Se um conceito necessário ainda não estiver neste glossário, registre-o aqui antes de usá-lo em código ou documentação (`/domain-modeling`).
- Decisões arquiteturais adicionais são registradas como novos ADRs em `docs/adr/`, numerados sequencialmente.
