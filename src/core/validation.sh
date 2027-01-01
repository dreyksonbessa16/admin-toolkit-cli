#!/usr/bin/env bash
#
# validation.sh — Verificações e validações do ambiente
# Valida pré-requisitos antes da inicialização da TUI.
# Quando um pré-requisito está ausente ou incompatível, exibe instruções de instalação.

set -euo pipefail

# shellcheck source=./config.sh
source "$(atk_core_path config.sh)"
# shellcheck source=./ferramentas.sh
source "$(atk_core_path ferramentas.sh)"

# Verifica se um comando está disponível no PATH.
atk_command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Valida a disponibilidade do interpretador python3.
atk_validate_python3() {
    if ! atk_command_exists python3; then
        echo "Erro: interpretador python3 não encontrado." >&2
        echo "Instale o Python 3.10 ou superior:" >&2
        echo "  sudo apt update && sudo apt install -y python3" >&2
        return 1
    fi
    return 0
}

# Valida se a versão do Python atende ao mínimo exigido (3.10).
atk_validate_python_version() {
    local version_output
    version_output="$(python3 --version 2>&1)" || {
        echo "Erro: não foi possível determinar a versão do Python." >&2
        return 1
    }

    # Extrai major.minor da saída tipo "Python 3.11.2"
    local python_version
    python_version="$(echo "${version_output}" | grep -oE '[0-9]+\.[0-9]+' | head -n1)"

    if [[ -z "${python_version}" ]]; then
        echo "Erro: não foi possível interpretar a versão do Python: ${version_output}" >&2
        return 1
    fi

    local major minor
    major="$(echo "${python_version}" | cut -d. -f1)"
    minor="$(echo "${python_version}" | cut -d. -f2)"

    if (( major < ATK_MIN_PYTHON_MAJOR )) || { (( major == ATK_MIN_PYTHON_MAJOR )) && (( minor < ATK_MIN_PYTHON_MINOR )); }; then
        echo "Erro: versão do Python insuficiente (${python_version})." >&2
        echo "É necessário Python ${ATK_MIN_PYTHON_MAJOR}.${ATK_MIN_PYTHON_MINOR} ou superior." >&2
        echo "Instale ou atualize o Python 3:" >&2
        echo "  sudo apt update && sudo apt install -y python3" >&2
        return 1
    fi

    return 0
}

# Valida a disponibilidade do jq (serializador JSON do logger).
atk_validate_jq() {
    if ! atk_command_exists jq; then
        echo "Erro: jq não encontrado." >&2
        echo "Instale o jq para permitir a geração de logs em JSONL:" >&2
        echo "  sudo apt update && sudo apt install -y jq" >&2
        return 1
    fi
    return 0
}

# Valida as permissões necessárias para executar os arquivos da aplicação.
atk_validate_permissions() {
    local project_root="$1"
    local atk_entrypoint="${project_root}/atk"

    if [[ ! -x "${atk_entrypoint}" ]]; then
        echo "Erro: o entrypoint ./atk não tem permissão de execução." >&2
        echo "Corrija com: chmod +x ./atk" >&2
        return 1
    fi
    return 0
}

# Executa todas as validações de pré-requisitos.
# Retorna 0 se todas passarem, 1 se alguma falhar.
atk_validar_prerequisitos() {
    local project_root="$1"
    local erros=0

    echo "Validando pré-requisitos do ATK..."

    if ! atk_validate_python3; then
        erros=$((erros + 1))
    fi

    if ! atk_validate_python_version; then
        erros=$((erros + 1))
    fi

    if ! atk_validate_jq; then
        erros=$((erros + 1))
    fi

    if ! atk_validate_permissions "${project_root}"; then
        erros=$((erros + 1))
    fi

    # Detecção dinâmica de ferramentas (arquivo central, conforme história 33 da spec).
    if ! atk_ferramentas_verificar_todas "núcleo" "${ATK_FERRAMENTAS_NUCLEO[@]}"; then
        erros=$((erros + 1))
    fi

    if (( erros > 0 )); then
        echo "Falha na validação de ${erros} pré-requisito(s). Corrija os itens acima antes de iniciar a TUI." >&2
        return 1
    fi

    echo "Pré-requisitos validados com sucesso."
    return 0
}
