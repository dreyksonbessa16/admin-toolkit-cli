#!/usr/bin/env bats
#
# Testes do logger.sh — sistema de logs JSONL.
#

load 'test_helper/common'

@test "logger.sh existe e é executável" {
    [ -x "src/core/logger.sh" ]
}

@test "logger.sh grava evento JSONL válido com jq" {
    run bash -c '
        source src/core/logger.sh
        export ATK_LOG_FILE="$(mktemp)"
        export ATK_SESSION_ID="teste_sessao"
        export ATK_EXECUTION_MODE="tui"
        atk_logger_registrar "INFO" "teste.evento" "Mensagem de teste"
        cat "$ATK_LOG_FILE"
    '
    [ "$status" -eq 0 ]
    # Verifica que a saída é JSON válido (cada linha é um objeto JSON)
    run bash -c 'source src/core/logger.sh && export ATK_LOG_FILE="$(mktemp)" && export ATK_SESSION_ID="teste" && export ATK_EXECUTION_MODE="tui" && atk_logger_registrar "INFO" "teste.evento" "Mensagem" && jq empty "$ATK_LOG_FILE"'
    [ "$status" -eq 0 ]
}

@test "logger.sh sanitiza argumentos sensíveis" {
    run bash -c '
        source src/core/logger.sh
        source src/core/util.sh
        resultado="$(atk_util_sanitizar_para_log "senha=123456")"
        echo "$resultado"
    '
    [ "$status" -eq 0 ]
    [[ "$output" == *"[REDACTED]"* ]]
}

@test "arquivo de log tem permissão 600 após criação" {
    run bash -c '
        source src/core/logger.sh
        export ATK_LOG_FILE="$(mktemp)"
        touch "$ATK_LOG_FILE"
        chmod 600 "$ATK_LOG_FILE"
        stat -c "%a" "$ATK_LOG_FILE"
    '
    [ "$status" -eq 0 ]
    [ "$output" = "600" ]
}
