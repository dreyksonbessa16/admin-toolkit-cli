# ADR-0003 — Ponto de entrada único `./atk`

## Status

Aceito

## Contexto

O projeto deve ter um único ponto de entrada público para a aplicação.

## Decisão

- O arquivo executável `./atk` na raiz do repositório é o único ponto de entrada.
- A versão é lida de um arquivo `VERSION` na raiz do projeto (única fonte de verdade), sem depender de Python, do ambiente virtual ou do Textual.
- Comportamentos nesta entrega:
  - `./atk`: inicializa a aplicação e abre a TUI.
  - `./atk --help`: apresenta ajuda (sem depender do logger nem de dependências Python).
  - `./atk --version`: apresenta a versão lida do arquivo `VERSION` (sem depender do logger nem de dependências Python).
  - Argumentos não reconhecidos: erro com orientação de uso.
- Não implementar comandos de ferramentas nesta entrega.
- O `./atk` é implementado em Bash e valida pré-requisitos antes de iniciar a TUI.
- A versão também deverá ser disponibilizada para a TUI e para os registros de log.

## Consequências

- Positivo: interface única e previsível para o usuário; ajuda/versão funcionam sem inicializar a TUI; versão centralizada facilita futuras automações de release.
- Negativo: a validação de pré-requisitos (Python, dependências, venv, `jq`) deve ser feita em Bash antes de qualquer chamada Python.
