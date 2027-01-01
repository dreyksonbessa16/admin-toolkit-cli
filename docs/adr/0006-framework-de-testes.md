# ADR-0006 — Frameworks de testes

## Status

Aceito

## Contexto

O projeto requer testes automatizados para scripts Bash, interface Python e integração entre as camadas, sem que o `./atk` instale dependências automaticamente.

## Decisão

- Testes Bash: **Bats** (Bash Automated Testing System) — para bootstrap, dispatcher, configurações, logger, utilitários e códigos de saída.
- Testes Python: **pytest** — para inicialização da aplicação, componentes, integração com Bash, propagação de variáveis de ambiente, tratamento de erros e timeout.
- Testes de TUI: **Textual Pilot** — para navegação, atalhos, abertura/encerramento, interações, timeout e restauração do terminal.
- Organização: `tests/bash/` (`.bats`) e `tests/ui/` (`test_*.py`).
- Dependências de desenvolvimento (Bats, pytest, Textual) estão separadas das dependências de execução e são instaladas explicitamente pelo desenvolvedor.
- O `./atk` nunca instala dependências automaticamente.

## Consequências

- Positivo: cobertura das três camadas; execução explícita e controlada; sem surpresas de dependência em runtime.
- Negativo: o desenvolvedor precisa preparar o ambiente de desenvolvimento (venv + Bats) antes de rodar os testes.
