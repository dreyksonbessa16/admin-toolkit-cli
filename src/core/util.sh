#!/usr/bin/env bash
#
# util.sh — Funções utilitárias genéricas e reutilizáveis
# Prioriza compatibilidade com Bash (não impõe POSIX sh, pois todo o núcleo é Bash).
# Não contém regras específicas de funcionalidades.

# Gera um identificador de sessão único baseado em data/hora e PID.
# (Verificação de comandos disponíveis fica em validation.sh: atk_command_exists.)
atk_util_gerar_session_id() {
    local data_hora
    data_hora="$(date +%Y%m%d_%H%M%S)"
    local pid
    pid="$$"
    local usuario
    usuario="$(whoami 2>/dev/null || echo 'desconhecido')"
    printf 'sess_%s_%s_%s' "${data_hora}" "${usuario}" "${pid}"
}

# Sanitiza uma string removendo caracteres potencialmente sensíveis para logs.
# Substitui padrões comuns de credenciais por [REDACTED].
atk_util_sanitizar_para_log() {
    local entrada="$1"
    # Remove valores após sinais de = ou : que pareçam senhas/tokens (heurística simples).
    entrada="$(echo "${entrada}" | sed -E 's/(password|senha|token|chave|secret|key)=[^& ]*/\1=[REDACTED]/gI')"
    entrada="$(echo "${entrada}" | sed -E 's/(password|senha|token|chave|secret|key):[^& ]*/\1:[REDACTED]/gI')"
    printf '%s' "${entrada}"
}
