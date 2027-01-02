# ADR-0007 — Pasta de ferramentas administrativas (`src/ferramentas/`)

## Status

Aceito — revisa parcialmente o ADR-0001.

## Contexto

O ADR-0001 definiu que todo o Bash vive em `src/core/`, sem distinguir a infraestrutura do núcleo (bootstrap, dispatcher, logger, validação) das ferramentas administrativas/consultas entrega a entrega (visão geral, firewall, VPN, Docker, serviços, atualizações). À medida que novas funcionalidades são implementadas, manter tudo em `src/core/` mistura dois papéis e dificulta localizar e testar cada ferramenta.

Há também `src/core/ferramentas.sh`, que **não** é uma pasta nem uma ferramenta administrativa: é o arquivo central com a lista de pré-requisitos externos (`bash`, `jq`, `python3`, ...) usado pela detecção dinâmica (história 33 da spec).

## Decisão

- Ferramentas administrativas e de consulta implementadas em Bash vivem em `src/ferramentas/`, uma pasta irmã de `src/core/` e `src/ui/`.
- A primeira ferramenta é `src/ferramentas/visao-geral.sh`, chamada diretamente por `./atk visao-geral` (não passa pelo `dispatcher.sh`, pois é uma consulta de sistema e não uma operação administrativa parametrizada).
- `src/core/` permanece com a infraestrutura do núcleo: `bootstrap.sh`, `common.sh`, `config.sh`, `dispatcher.sh`, `logger.sh`, `validation.sh`, `util.sh` e `ferramentas.sh` (detecção de pré-requisitos).
- O ponto de entrada `./atk` continua sendo a única interface pública (ADR-0003); a separação Bash/Python (ADR-0001) e a integração por subprocesso (ADR-0005) são mantidas.
- Esta decisão **revisa parcialmente o ADR-0001**: a afirmação de que "operações ... vivem em `src/core/`" passa a valer para a infraestrutura do núcleo; as ferramentas vivem em `src/ferramentas/`.

## Consequências

- Positivo: separação clara entre núcleo e ferramentas; cada funcionalidade tem seu script nomeado após o comando (`visao-geral.sh` para `./atk visao-geral`); testes Bats por ferramenta em `tests/bash/`.
- Negativo: `src/core/ferramentas.sh` e `src/ferramentas/` têm nomes parecidos com significados distintos; o ADR-0001 precisou de revisão explícita.
