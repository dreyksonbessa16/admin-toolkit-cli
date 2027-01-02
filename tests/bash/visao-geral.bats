#!/usr/bin/env bats
#
# Testes do visao-geral.sh — coleta de informações do sistema em JSON.
#

load 'test_helper/common'

@test "visao-geral.sh existe e é executável" {
    [ -x "src/ferramentas/visao-geral.sh" ]
}

@test "visao-geral.sh gera JSON válido" {
    run bash src/ferramentas/visao-geral.sh
    [ "$status" -eq 0 ]
    echo "$output" | jq -e . >/dev/null
}

@test "gerar_relatorio inclui report_details.date_generated" {
    run bash -c 'source src/ferramentas/visao-geral.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    data="$(echo "$output" | jq -r '.report_details.date_generated')"
    [ -n "$data" ]
    [ "$data" != "null" ]
}

@test "gerar_relatorio inclui campos de hardware" {
    run bash -c 'source src/ferramentas/visao-geral.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    for campo in model memory processor graphics graphics_1 disk_capacity; do
        valor="$(echo "$output" | jq -r ".hardware.${campo}")"
        [ "$valor" != "null" ]
    done
}

@test "gerar_relatorio inclui campos de software" {
    run bash -c 'source src/ferramentas/visao-geral.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    for campo in firmware_version os_name os_build os_type gnome_version windowing_system kernel_version; do
        valor="$(echo "$output" | jq -r ".software.${campo}")"
        [ "$valor" != "null" ]
    done
}

@test "gerar_relatorio inclui system_info.uptime e system_info.ssh" {
    run bash -c 'source src/ferramentas/visao-geral.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [ "$(echo "$output" | jq -r '.system_info.uptime')" != "null" ]
    [ "$(echo "$output" | jq -r '.system_info.ssh')" != "null" ]
}

@test "kernel_version inclui o nome do kernel" {
    run bash -c 'source src/ferramentas/visao-geral.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$(echo "$output" | jq -r '.software.kernel_version')" == Linux\ * ]]
}

@test "./atk visao-geral retorna JSON válido" {
    run ./atk visao-geral
    [ "$status" -eq 0 ]
    echo "$output" | jq -e . >/dev/null
}

@test "./atk --help não anuncia --json" {
    run ./atk --help
    [ "$status" -eq 0 ]
    [[ "$output" != *"--json"* ]]
    [[ "$output" == *"./atk visao-geral"* ]]
}
