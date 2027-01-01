#!/usr/bin/env bats
#
# Testes do util.sh — funções utilitárias genéricas.
#

load 'test_helper/common'

@test "util.sh existe e é executável" {
    [ -x "src/core/util.sh" ]
}

@test "atk_util_gerar_session_id gera identificador único" {
    run bash -c 'source src/core/util.sh && id1="$(atk_util_gerar_session_id)" && id2="$(atk_util_gerar_session_id)" && echo "$id1" && echo "$id2"'
    [ "$status" -eq 0 ]
    [ "${lines[0]}" != "${lines[1]}" ]
}

@test "atk_util_command_exists retorna 0 para comando existente" {
    run bash -c 'source src/core/util.sh && atk_util_command_exists bash'
    [ "$status" -eq 0 ]
}

@test "atk_util_command_exists retorna 1 para comando inexistente" {
    run bash -c 'source src/core/util.sh && atk_util_command_exists comando_que_nao_existe_xyz'
    [ "$status" -eq 1 ]
}
