# Issue tracker: Trello (via MCP)

Issues e specs deste repositório vivem como cards no Trello, gerenciados através do servidor MCP do Trello (`trello` MCP server), e não via CLI `gh` nem arquivos markdown locais.

## Convenções

- Cada issue/spec é um card em um quadro do Trello dedicado a este repositório.
- O título do card é o título da issue; a descrição do card é o corpo da issue.
- Labels de triagem (veja `triage-labels.md`) são registrados como etiquetas (labels) do card Trello.
- Comentários e histórico ficam nos comentários do card.

## Quando uma skill diz "publish to the issue tracker"

Crie um card no quadro do Trello deste repositório via MCP (`trelloWriteCard`), com o título e o corpo da issue.

## Quando uma skill diz "fetch the relevant ticket"

Leia o card do Trello referenciado via MCP (`trelloReadCard`), incluindo seus comentários/atividade.

## Operações de wayfinding

Usadas por `/wayfinder`. O **mapa** é um card especial do quadro; os **tickets filhos** são cards vinculados.

- **Mapa**: card rotulado como mapa, contendo Notes / Decisions-so-far / Fog.
- **Ticket filho**: card vinculado ao mapa, com a pergunta no corpo e `Type:` (`research`/`prototype`/`grilling`/`task`) e `Status:` (`claimed`/`resolved`).
- **Bloqueio**: card bloqueado referencia o(s) bloqueador(es); desbloqueado quando todos os bloqueadores estão resolvidos.
- **Fronteira**: cards abertos, desbloqueados e não reivindicados; o primeiro vence.
- **Reivindicar**: marque `Status: claimed` no card.
- **Resolver**: anexe a resposta, marque `Status: resolved` e aponte o contexto ao mapa.

PRs como superfície de requisição: não (desligado).
