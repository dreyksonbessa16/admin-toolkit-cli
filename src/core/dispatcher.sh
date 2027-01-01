#!/usr/bin/env bash
#
# dispatcher.sh — Encaminhamento de comandos para o núcleo Bash
# Direciona chamadas da TUI para os respectivos scripts de operação.
# Nenhum comando de ferramenta administrativa é implementado nesta entrega.

# shellcheck source=./common.sh
source "$(atk_core_path common.sh)"
# shellcheck source=./config.sh
source "$(atk_core_path config.sh)"

# Encaminha um comando para o respectivo script ou operação do núcleo.
# Atualmente não há comandos de ferramenta implementados.
atk_dispatcher_encaminhar() {
    local comando="$1"
    shift || true

    echo "Comando '${comando}' não implementado nesta entrega do ATK." >&2
    return 0
}
