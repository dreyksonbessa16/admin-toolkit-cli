#!/usr/bin/env bash
#
# config.sh — Configurações centrais do ATK
# Define caminhos, permissões e constantes usadas pelo núcleo e pela interface.

# Diretório de logs base (não versionado; criado em tempo de execução).
ATK_LOG_DIR="logs"
ATK_LOG_DIR_UI="${ATK_LOG_DIR}/ui"
ATK_LOG_DIR_CLI="${ATK_LOG_DIR}/cli"

# Permissões recomendadas (conforme ADR-0002).
ATK_LOG_DIR_PERMISSIONS="700"
ATK_LOG_FILE_PERMISSIONS="600"

# Versão mínima do Python exigida (major.minor).
ATK_MIN_PYTHON_MAJOR=3
ATK_MIN_PYTHON_MINOR=10

# Nome do arquivo de versão na raiz do projeto.
ATK_VERSION_FILE="VERSION"

# Modos de execução.
ATK_MODE_TUI="tui"
ATK_MODE_CLI="cli"
