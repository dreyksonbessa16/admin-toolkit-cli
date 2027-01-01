#!/usr/bin/env bash
#
# common.sh — Recursos compartilhados do núcleo Bash
# Fornece utilitários de detecção de ambiente e carregamento de configuração.

# Detecta o diretório raiz do projeto a partir da localização deste script.
atk_detect_project_root() {
    local script_dir
    script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    # src/core/ -> raiz do projeto
    local project_root
    project_root="$(cd "${script_dir}/../.." && pwd)"
    printf '%s' "${project_root}"
}

# Carrega o conteúdo do arquivo VERSION para a variável ATK_VERSION.
atk_load_version() {
    local project_root="$1"
    local version_file="${project_root}/VERSION"
    if [[ -f "${version_file}" ]]; then
        ATK_VERSION="$(<"${version_file}")"
    else
        ATK_VERSION="0.0.0"
    fi
    export ATK_VERSION
}

# Retorna o caminho absoluto para um arquivo dentro de src/core/.
atk_core_path() {
    local script_dir
    script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    printf '%s/%s' "${script_dir}" "$1"
}

# Carrega o catálogo de ferramentas disponíveis (detecção dinâmica).
atk_carregar_ferramentas() {
    source "$(atk_core_path ferramentas.sh)"
}
