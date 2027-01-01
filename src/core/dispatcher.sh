#!/usr/bin/env bash
#
# dispatcher.sh — Encaminhamento de comandos para o núcleo Bash
# Direciona chamadas da TUI para os respectivos scripts de operação.
# Nenhum comando de ferramenta administrativa é implementado nesta entrega.

set -euo pipefail

# Função auxiliar para resolver caminhos de arquivos em src/core/.
atk_core_path() {
    local script_dir
    script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    printf '%s/%s' "${script_dir}" "$1"
}

# shellcheck source=./common.sh
source "$(atk_core_path common.sh)"
# shellcheck source=./config.sh
source "$(atk_core_path config.sh)"

# Encaminha um comando para o respectivo script ou operação do núcleo.
atk_dispatcher_encaminhar() {
    local comando="$1"
    shift || true

    case "${comando}" in
        info-sistema)
            source "$(atk_core_path info-sistema.sh)"
            gerar_relatorio
            ;;
        *)
            echo "Comando '${comando}' não implementado nesta entrega do ATK." >&2
            return 127
            ;;
    esac
}

# Se executado diretamente (não sourceado), encaminha o comando recebido.
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    atk_dispatcher_encaminhar "$@"
fi
