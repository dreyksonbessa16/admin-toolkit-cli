#!/usr/bin/env bash
#
# bootstrap.sh — Inicialização e preparação do núcleo
# Carrega configurações, valida pré-requisitos e prepara os diretórios de logs.

# shellcheck source=./common.sh
source "$(atk_core_path common.sh)"
# shellcheck source=./config.sh
source "$(atk_core_path config.sh)"
# shellcheck source=./validation.sh
source "$(atk_core_path validation.sh)"

# Prepara os diretórios de logs com as permissões recomendadas.
# Não cria logs para --help nem --version (tratado no entrypoint).
atk_preparar_diretorios_logs() {
    local project_root="$1"

    # Cria logs/ui/ e logs/cli/ se não existirem.
    mkdir -p "${project_root}/${ATK_LOG_DIR_UI}"
    mkdir -p "${project_root}/${ATK_LOG_DIR_CLI}"

    # Aplica permissões 700 aos diretórios.
    chmod 700 "${project_root}/${ATK_LOG_DIR}" 2>/dev/null || true
    chmod 700 "${project_root}/${ATK_LOG_DIR_UI}" 2>/dev/null || true
    chmod 700 "${project_root}/${ATK_LOG_DIR_CLI}" 2>/dev/null || true

    echo "Diretórios de logs preparados em ${project_root}/${ATK_LOG_DIR}/"
}

# Inicializa o núcleo: detecta raiz, carrega versão, valida pré-requisitos, prepara logs.
atk_bootstrap() {
    local project_root
    project_root="$(atk_detect_project_root)"
    export ATK_PROJECT_ROOT="${project_root}"

    atk_load_version "${project_root}"

    # Executa validações de pré-requisitos.
    if ! atk_validar_prerequisitos "${project_root}"; then
        return 1
    fi

    # Prepara diretórios de logs apenas quando vamos realmente executar a TUI
    # (não para --help nem --version, que são tratados antes deste ponto).
    atk_preparar_diretorios_logs "${project_root}"

    return 0
}
