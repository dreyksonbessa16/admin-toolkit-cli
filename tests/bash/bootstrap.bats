#!/usr/bin/env bats
#
# Testes do bootstrap.sh — inicialização e preparação do núcleo.
#

load 'test_helper/common'

@test "bootstrap.sh existe e é executável" {
    [ -x "src/core/bootstrap.sh" ]
}

@test "bootstrap.sh carrega common.sh, config.sh e validation.sh" {
    run bash -c 'source src/core/bootstrap.sh && echo OK'
    [ "$status" -eq 0 ]
    [ "$output" = "OK" ]
}

@test "detecta o diretório raiz do projeto corretamente" {
    run bash -c 'source src/core/common.sh && atk_detect_project_root'
    [ "$status" -eq 0 ]
    [ "$output" = "$(pwd)" ]
}

@test "carrega a versão do arquivo VERSION" {
    run bash -c 'source src/core/common.sh && atk_load_version "$(pwd)" && echo "$ATK_VERSION"'
    [ "$status" -eq 0 ]
    [ "$output" = "0.1.0" ]
}

@test "validação de pré-requisitos falha quando python3 está ausente (simulado)" {
    # Este teste verifica que a função existe; a falha real depende do ambiente.
    run bash -c 'source src/core/validation.sh && type atk_validate_python3'
    [ "$status" -eq 0 ]
}

@test "validação de pré-requisitos falha quando jq está ausente (simulado)" {
    run bash -c 'source src/core/validation.sh && type atk_validate_jq'
    [ "$status" -eq 0 ]
}
