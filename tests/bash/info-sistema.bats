#!/usr/bin/env bats
#
# Testes do info-sistema.sh — coleta de informações do sistema.
#

load 'test_helper/common'

@test "info-sistema.sh existe e é executável" {
    [ -x "src/core/info-sistema.sh" ]
}

@test "info-sistema.sh gera relatório com cabeçalho System Details Report" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"# System Details Report"* ]]
}

@test "info-sistema.sh inclui seção Hardware Information" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"## Hardware Information"* ]]
}

@test "info-sistema.sh inclui seção Software Information" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"## Software Information"* ]]
}

@test "info-sistema.sh inclui Hardware Model" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Hardware Model:**"* ]]
}

@test "info-sistema.sh inclui Memory" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Memory:**"* ]]
}

@test "info-sistema.sh inclui Processor" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Processor:**"* ]]
}

@test "info-sistema.sh inclui Graphics" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Graphics:**"* ]]
}

@test "info-sistema.sh inclui Disk Capacity" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Disk Capacity:**"* ]]
}

@test "info-sistema.sh inclui Firmware Version" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Firmware Version:**"* ]]
}

@test "info-sistema.sh inclui OS Name" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**OS Name:**"* ]]
}

@test "info-sistema.sh inclui OS Build" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**OS Build:**"* ]]
}

@test "info-sistema.sh inclui OS Type" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**OS Type:**"* ]]
}

@test "info-sistema.sh inclui GNOME Version" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**GNOME Version:**"* ]]
}

@test "info-sistema.sh inclui Windowing System" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Windowing System:**"* ]]
}

@test "info-sistema.sh inclui Kernel Version" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Kernel Version:**"* ]]
}

@test "info-sistema.sh inclui Date generated" {
    run bash -c 'source src/core/info-sistema.sh && gerar_relatorio'
    [ "$status" -eq 0 ]
    [[ "$output" == *"**Date generated:**"* ]]
}

@test "dispatcher.sh encaminha info-sistema com código 0" {
    run bash -c 'source src/core/dispatcher.sh && atk_dispatcher_encaminhar info-sistema; echo $?'
    [ "$status" -eq 0 ]
    [ "${lines[-1]}" = "0" ]
    [[ "${lines[0]}" == *"# System Details Report"* ]]
}
