#!/usr/bin/env bats
#
# Testes da validação de pré-requisitos.
#

load 'test_helper/common'

@test "validation.sh existe e é executável" {
    [ -x "src/core/validation.sh" ]
}

@test "atk_validate_python3 retorna 0 quando python3 está disponível" {
    if command -v python3 >/dev/null 2>&1; then
        run bash -c 'source src/core/validation.sh && atk_validate_python3'
        [ "$status" -eq 0 ]
    else
        skip "python3 não instalado neste ambiente"
    fi
}

@test "atk_validate_jq retorna 0 quando jq está disponível" {
    if command -v jq >/dev/null 2>&1; then
        run bash -c 'source src/core/validation.sh && atk_validate_jq'
        [ "$status" -eq 0 ]
    else
        skip "jq não instalado neste ambiente"
    fi
}

@test "atk_validar_prerequisitos existe e é chamável" {
    run bash -c 'source src/core/validation.sh && type atk_validar_prerequisitos'
    [ "$status" -eq 0 ]
}

@test "arquivo VERSION existe na raiz do projeto" {
    [ -f "VERSION" ]
    [ "$(cat VERSION)" = "0.1.0" ]
}

@test "atk é executável" {
    [ -x "./atk" ]
}

@test "./atk --help exibe ajuda sem depender do Python" {
    run ./atk --help
    [ "$status" -eq 0 ]
    [[ "$output" == *"Admin Toolkit CLI"* ]]
    [[ "$output" == *"--help"* ]]
    [[ "$output" == *"--version"* ]]
}

@test "./atk --version exibe a versão do arquivo VERSION" {
    run ./atk --version
    [ "$status" -eq 0 ]
    [[ "$output" == *"Admin Toolkit CLI v0.1.0"* ]]
}

@test "./atk com argumento não reconhecido retorna erro" {
    run ./atk --argumento-invalido
    [ "$status" -eq 1 ]
    [[ "$output" == *"não reconhecido"* ]]
    [[ "$output" == *"--help"* ]]
}
