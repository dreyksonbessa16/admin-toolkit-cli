# Docs de Domínio

Como as skills de engenharia devem consumir a documentação de domínio deste repositório ao explorar a base de código.

## Antes de explorar, leia estes

- **`GLOSSARY.md`** na raiz do repositório, ou
- **`GLOSSARY-MAP.md`** na raiz do repositório, se existir: ele aponta para um `GLOSSARY.md` por contexto. Leia cada um relevante para o assunto.
- **`docs/adr/`**: leia os ADRs que tocam a área em que você está prestes a trabalhar.

Se algum desses arquivos não existir, **siga em silêncio**. Não sinalize a ausência; não sugira criá-los de antemão. A skill `/domain-modeling` os cria de forma preguiçosa quando termos ou decisões realmente forem resolvidos.

## Estrutura de arquivos

Repositório de contexto único:

```
/ ├── GLOSSARY.md
 ├── docs/adr/
 │   ├── 0001-...
 │   └── 0002-...
 └── src/
```

## Use o vocabulário do glossário

Quando sua saída nomear um conceito de domínio (título de issue, proposta de refactor, hipótese, nome de teste), use o termo como definido em `GLOSSARY.md`. Não derive para sinônimos que o glossário evita explicitamente.

Se o conceito que você precisa ainda não estiver no glossário, isso é um sinal: ou você está inventando uma linguagem que o projeto não usa (reconsidere) ou há uma lacuna real (anote-a para `/domain-modeling`).

## Sinalize conflitos de ADR

Se sua saída contradiz um ADR existente, exponha isso explicitamente em vez de sobrescrever em silêncio:

> _Contradiz o ADR-0007 (...), mas vale reabrir porque…_
