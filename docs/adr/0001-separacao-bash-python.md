# ADR-0001 — Separação de responsabilidades entre Bash (núcleo) e Python + Textual (interface)

## Status

Aceito (revisado parcialmente pelo [ADR-0007](./0007-pasta-de-ferramentas.md))

## Contexto

O Admin Toolkit CLI precisa de uma interface de terminal interativa (TUI) moderna e de um núcleo funcional para operações administrativas. Duas linguagens estão envolvidas: Bash para o núcleo e Python + Textual para a interface.

## Decisão

- **Bash** é a fonte de verdade das funcionalidades: infraestrutura, regras de negócio, validações e utilitários vivem em `src/core/`; ferramentas administrativas e de consulta vivem em `src/ferramentas/` (revisão registrada no [ADR-0007](./0007-pasta-de-ferramentas.md)).
- **Python + Textual** é responsável exclusivamente pela camada de apresentação: renderização, navegação por teclado, telas e componentes visuais.
- A TUI nunca implementa regras de negócio nem reproduz funcionalidades do Bash. Quando precisa executar uma operação, chama o respectivo script Bash por subprocesso.
- Os scripts Bash são executáveis diretamente pelo CLI e reutilizáveis pela TUI.

## Consequências

- Positivo: separação clara de camadas; núcleo testável independentemente da interface; reutilização dos scripts Bash.
- Negativo: complexidade de integração (propagação de session ID, passagem segura de argumentos, tratamento de código de saída entre processos).
- A interface depende do núcleo; o núcleo não depende da interface.
