#!/usr/bin/env bash
#
# ferramentas.sh — Detecção dinâmica de ferramentas disponíveis
# Lista central de ferramentas exigidas pelo ATK, usada pela interface
# para evitar retrabalho quando o ambiente mudar.

# Ferramentas necessárias para o núcleo Bash.
ATK_FERRAMENTAS_NUCLEO=(
    "bash"
    "jq"
    "mkdir"
    "chmod"
    "touch"
    "date"
    "whoami"
    "hostname"
    "cut"
    "grep"
    "sed"
)

# Ferramentas necessárias para a interface Python + Textual.
ATK_FERRAMENTAS_UI=(
    "python3"
    "pip3"
    "venv"
)

# Verifica se todas as ferramentas de uma lista estão disponíveis.
# Retorna 0 se todas estiverem presentes, 1 caso contrário.
atk_ferramentas_verificar_todas() {
    local categoria="$1"
    shift
    local ferramentas=("$@")
    local faltando=()

    for ferramenta in "${ferramentas[@]}"; do
        if ! command -v "${ferramenta}" >/dev/null 2>&1; then
            faltando+=("${ferramenta}")
        fi
    done

    if (( ${#faltando[@]} > 0 )); then
        echo "Ferramentas ausentes para ${categoria}: ${faltando[*]}" >&2
        return 1
    fi

    return 0
}

# Exporta as listas para uso por outros scripts.
export -f atk_ferramentas_verificar_todas 2>/dev/null || true
