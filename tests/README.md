# Testes Automatizados — Admin Toolkit CLI (ATK)

Este diretório contém testes automatizados para as três camadas do projeto:

- `tests/bash/` — testes Bats para o núcleo Bash (bootstrap, dispatcher, logger, validação, utilitários, códigos de saída, permissões de logs).
- `tests/ui/` — testes pytest + Textual Pilot para a interface Python (inicialização, componentes, integração com Bash, variáveis de ambiente, tratamento de erros, timeout de inatividade).

## Execução dos testes

### Preparar ambiente de desenvolvimento

```bash
# Criar ambiente virtual
python3 -m venv .venv

# Ativar o ambiente virtual
source .venv/bin/activate

# Instalar dependências de execução e desenvolvimento
pip install -e ".[dev]"
```

### Executar testes Bash (Bats)

O Bats não é instalado automaticamente pelo `./atk`. Instale explicitamente:

```bash
# Instalar Bats (exemplo via apt ou curl)
sudo apt install -y bats   # ou siga https://github.com/bats-core/bats-core

# Executar todos os testes Bash
bats tests/bash/

# Executar um teste específico
bats tests/bash/validation.bats
```

### Executar testes Python (pytest)

```bash
# Executar todos os testes Python
pytest tests/ui/

# Executar um teste específico
pytest tests/ui/test_app.py -v
```

### Observações

- O `./atk` nunca instala dependências automaticamente.
- Dependências de desenvolvimento estão separadas das dependências de execução em `pyproject.toml`.
- Os testes devem ser reproduzíveis e documentados.
