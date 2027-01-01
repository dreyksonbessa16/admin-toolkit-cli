#!/usr/bin/env bash
#
# bootstrap.sh — Inicialização e preparação do núcleo
# Carrega configurações, valida pré-requisitos, prepara diretórios de logs
# e inicializa o logger para a sessão.

set -euo pipefail

# Função auxiliar para resolver caminhos de arquivos em src/core/.
# Definida aqui para evitar dependência circular com common.sh.
atk_core_path() {
    local script_dir
    script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    printf '%s/%s' "${script_dir}" "$1"
}

# shellcheck source=./common.sh
source "$(atk_core_path common.sh)"
# shellcheck source=./config.sh
source "$(atk_core_path config.sh)"
# shellcheck source=./validation.sh
source "$(atk_core_path validation.sh)"
# shellcheck source=./logger.sh
source "$(atk_core_path logger.sh)"
# shellcheck source=./ferramentas.sh
source "$(atk_core_path ferramentas.sh)"

# Inicializa o núcleo: detecta raiz, carrega versão, valida pré-requisitos,
# prepara diretórios de logs e inicializa o logger para a sessão.
# Não cria logs para --help nem --version (tratado no entrypoint antes deste ponto).
atk_bootstrap() {
    local project_root
    project_root="$(atk_detect_project_root)"
    export ATK_PROJECT_ROOT="${project_root}"

    atk_load_version "${project_root}"

    # Executa validações de pré-requisitos (inclui detecção dinâmica de ferramentas).
    if ! atk_validar_prerequisitos "${project_root}"; then
        return 1
    fi

    # Prepara diretórios de logs (responsabilidade do logger, conforme ADR-0002).
    atk_preparar_diretorios_logs "${project_root}"

    # Inicializa o logger para a sessão TUI (cria arquivo de log exclusivo por sessão).
    atk_logger_inicializar "${ATK_MODE_TUI}"

    return 0
}
