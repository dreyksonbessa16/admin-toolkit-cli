# ADR-0002 — Sistema de logs centralizado em JSONL

## Status

Aceito

## Contexto

O projeto requer um sistema de logs estruturado para sessões TUI e execuções CLI, com eventos de início/encerramento, erros, duração, resultado e código de saída.

## Decisão

- Logs gravados em **JSONL** (um objeto JSON por linha), um evento independente por linha.
- Responsabilidade: `bootstrap.sh` solicita ao `logger.sh` a preparação dos diretórios, que cria `logs/ui/` e `logs/cli/` com permissão `700` (arquivos `600`).
- Nome do arquivo: `session_{data_hora}_{user}_{id}.log` (TUI) e `session_{data_hora}_{user}_{id}_{comando}.log` (CLI).
- Cada inicialização da TUI gera um único arquivo de log; todas as operações da sessão compartilham o mesmo identificador.
- Serialização JSON: o logger é implementado em Bash e utiliza `jq` como serializador JSON, garantindo escape correto de aspas, barras invertidas, quebras de linha, tabulações, caracteres de controle e Unicode.
- Nunca gravar senhas, tokens, chaves privadas ou credenciais; sanitizar argumentos sensíveis.
- Comandos informativos (`--help`, `--version`) não dependem do logger nem de `jq`.
- Falhas do logger não são ignoradas silenciosamente.
- O `.gitignore` continua ignorando `logs/` e `*.log`; os diretórios não são versionados.

## Consequências

- Positivo: rastreabilidade por session ID; fácil consumo por ferramentas de análise de log; separação entre sessões TUI e CLI.
- Negativo: geração de JSON estruturado em Bash exige cuidado com escapamento; arquivos de log não são versionados pelo git (`logs/` está no `.gitignore`).
