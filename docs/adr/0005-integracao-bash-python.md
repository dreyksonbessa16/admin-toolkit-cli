# ADR-0005 — Integração entre Bash (núcleo) e Python (interface)

## Status

Aceito

## Contexto

A TUI Python precisa executar operações implementadas em Bash, preservando a separação de responsabilidades e transmitindo argumentos de forma segura.

## Decisão

- A TUI chama scripts Bash por meio de `subprocess.run`, passando argumentos como array (cada argumento permanece separado, inclusive com espaços ou caracteres especiais).
- Nunca montar comandos por concatenação de strings nem passar argumentos como uma única string.
- No lado Bash, argumentos são recebidos e repassados com `"$@"`, nunca `$*`.
- Propagação da sessão via variáveis de ambiente: `ATK_SESSION_ID`, `ATK_LOG_FILE`, `ATK_EXECUTION_MODE`.
- Uma sessão TUI mantém o mesmo identificador e o mesmo arquivo de log durante toda sua execução; não se gera um novo identificador a cada chamada Bash.
- Para execuções CLI independentes, cada execução tem seu próprio identificador.
- O identificador de sessão é propagado para manter rastreabilidade nos logs.

## Consequências

- Positivo: passagem segura de argumentos; rastreabilidade por session ID; separação de camadas preservada.
- Negativo: exige disciplina consistente em ambos os lados (Python e Bash) quanto ao uso de arrays e `"$@"`.
