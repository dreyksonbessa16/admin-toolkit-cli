#!/usr/bin/env bats
#
# Testes do dispatcher.sh — encaminhamento de comandos para o núcleo Bash.
#

load 'test_helper/common'

@test "dispatcher.sh existe e é executável" {
    [ -x "src/core/dispatcher.sh" ]
}

@test "dispatcher.sh carrega common.sh e config.sh" {
    run bash -c 'source src/core/dispatcher.sh && echo OK'
    [ "$status" -eq 0 ]
    [ "$output" = "OK" ]
}

@test "atk_dispatcher_encaminhar existe e é chamável" {
    run bash -c 'source src/core/dispatcher.sh && type atk_dispatcher_encaminhar'
    [ "$status" -eq 0 ]
}

@test "dispatcher encaminha comando não implementado com código 0" {
    run bash -c 'source src/core/dispatcher.sh && atk_dispatcher_encaminhar "qualquer_coisa"; echo $?'
    [ "$status" -eq 0 ]
    [[ "$output" == *"não implementado nesta entrega"* ]]
    [[ "${lines[-1]}" = "0" ]]
}

@test "dispatcher aceita argumentos adicionais sem falhar" {
    run bash -c 'source src/core/dispatcher.sh && atk_dispatcher_encaminhar "qualquer_coisa" arg1 arg2; echo $?'
    [ "$status" -eq 0 ]
    [ "${lines[-1]}" = "0" ]
}
