#!/usr/bin/env bash
#
# logger.sh — Sistema centralizado de logs em JSONL
# Grava eventos estruturados (um objeto JSON por linha) usando jq como serializador.
# Nunca registra senhas, tokens, chaves privadas ou credenciais.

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
# shellcheck source=./util.sh
source "$(atk_core_path util.sh)"

# Prepara os diretórios de logs com as permissões recomendadas (ADR-0002).
# Responsabilidade do logger, solicitado pelo bootstrap.
atk_preparar_diretorios_logs() {
    local project_root="$1"

    mkdir -p "${project_root}/${ATK_LOG_DIR_UI}"
    mkdir -p "${project_root}/${ATK_LOG_DIR_CLI}"

    chmod 700 "${project_root}/${ATK_LOG_DIR}"
    chmod 700 "${project_root}/${ATK_LOG_DIR_UI}"
    chmod 700 "${project_root}/${ATK_LOG_DIR_CLI}"

    echo "Diretórios de logs preparados em ${project_root}/${ATK_LOG_DIR}/"
}

# Inicializa o logger para um modo de execução (tui ou cli).
# Define ATK_LOG_FILE com o caminho do arquivo de log da sessão.
atk_logger_inicializar() {
    local modo_execucao="$1"
    local session_id
    session_id="$(atk_util_gerar_session_id)"
    export ATK_SESSION_ID="${session_id}"
    export ATK_EXECUTION_MODE="${modo_execucao}"

    local project_root="${ATK_PROJECT_ROOT:-.}"
    local data_hora
    data_hora="$(date +%Y%m%d_%H%M%S)"
    local usuario
    usuario="$(whoami 2>/dev/null || echo 'desconhecido')"

    if [[ "${modo_execucao}" == "${ATK_MODE_TUI}" ]]; then
        ATK_LOG_FILE="${project_root}/${ATK_LOG_DIR_UI}/session_${data_hora}_${usuario}_${session_id}.log"
    else
        local comando="${2:-comando}"
        ATK_LOG_FILE="${project_root}/${ATK_LOG_DIR_CLI}/session_${data_hora}_${usuario}_${session_id}_${comando}.log"
    fi

    export ATK_LOG_FILE

    # Aplica permissão 600 ao arquivo de log. Falhas não são silenciadas.
    touch "${ATK_LOG_FILE}"
    chmod 600 "${ATK_LOG_FILE}"

    atk_logger_registrar "INFO" "session.start" "Sessão iniciada (modo=${modo_execucao}, session_id=${session_id})"
}

# Registra um evento no arquivo de log da sessão usando jq para serialização JSON.
# Parâmetros: nível evento mensagem [contexto_adicional]
atk_logger_registrar() {
    local nivel="$1"
    local evento="$2"
    local mensagem="$3"
    local contexto="${4:-}"

    local log_file="${ATK_LOG_FILE:-}"

    if [[ -z "${log_file}" ]]; then
        # Se não há arquivo de log configurado, ignora silenciosamente (ex.: --help/--version).
        return 0
    fi

    local timestamp
    timestamp="$(date --iso-8601=seconds 2>/dev/null || date -u +"%Y-%m-%dT%H:%M:%S%z")"
    local usuario
    usuario="$(whoami 2>/dev/null || echo 'desconhecido')"
    local hostname
    hostname="$(hostname 2>/dev/null || echo 'desconhecido')"

    # Sanitiza a mensagem e o contexto para não expor credenciais.
    mensagem="$(atk_util_sanitizar_para_log "${mensagem}")"
    contexto="$(atk_util_sanitizar_para_log "${contexto}")"

    jq -cn \
        --arg timestamp "${timestamp}" \
        --arg level "${nivel}" \
        --arg event "${evento}" \
        --arg message "${mensagem}" \
        --arg session_id "${ATK_SESSION_ID:-}" \
        --arg execution_mode "${ATK_EXECUTION_MODE:-}" \
        --arg user "${usuario}" \
        --arg hostname "${hostname}" \
        --arg context "${contexto}" \
        '{
            timestamp: $timestamp,
            level: $level,
            event: $event,
            message: $message,
            session_id: $session_id,
            execution_mode: $execution_mode,
            user: $user,
            hostname: $hostname,
            context: $context
        }' >> "${log_file}" 2>/dev/null || {
        echo "Erro: falha ao gravar log em ${log_file}" >&2
        return 1
    }

    return 0
}

# Registra o encerramento de uma sessão. Falhas não são silenciadas.
atk_logger_encerrar() {
    local motivo="${1:-encerramento_normal}"
    local duracao="${2:-0}"
    atk_logger_registrar "INFO" "session.end" "Sessão encerrada (motivo=${motivo}, duracao=${duracao}s)"
}
