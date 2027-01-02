#!/usr/bin/env bash
#
# visao-geral.sh — Ferramenta de consulta de informações do sistema
#
# Gera o relatório de visão geral do sistema em formato JSON.
# É chamada diretamente pelo entrypoint ./atk visao-geral.

set -euo pipefail

# ── Funções auxiliares ──────────────────────────────────────────────

obter_valor_arquivo() {
    local arquivo="$1"
    local padrao="$2"
    if [[ -f "${arquivo}" && -n "${padrao}" ]]; then
        grep -E "${padrao}" "${arquivo}" 2>/dev/null | head -n1 | cut -d= -f2- | tr -d '"' || echo "(null)"
    else
        echo "(null)"
    fi
}

# ── Informações de hardware ───────────────────────────────────────

obter_modelo_hardware() {
    local fabricante modelo
    fabricante="$(cat /sys/class/dmi/id/sys_vendor 2>/dev/null || true)"
    if [[ "${fabricante}" == "${fabricante^^}" ]]; then
        fabricante="${fabricante,,}"
        fabricante="${fabricante^}"
    fi
    modelo="$(cat /sys/class/dmi/id/product_version 2>/dev/null || true)"
    if [[ -z "${modelo}" || "${modelo}" == "(null)" ]]; then
        modelo="$(cat /sys/class/dmi/id/product_name 2>/dev/null || true)"
    fi
    if [[ -z "${modelo}" || "${modelo}" == "(null)" ]]; then
        modelo="$(dmidecode -s system-product-name 2>/dev/null | head -n1 || true)"
    fi
    echo "${fabricante:+${fabricante} }${modelo:-(null)}"
}

obter_memoria_gi() {
    local memoria_bytes
    memoria_bytes="$(grep -i MemTotal /proc/meminfo 2>/dev/null | awk '{print $2}' || echo "0")"
    if [[ "${memoria_bytes}" == "0" ]]; then
        echo "(null)"
    else
        local memoria_gib
        memoria_gib="$(awk -v bytes="${memoria_bytes}" 'BEGIN { printf "%.1f", bytes / 1024 / 1024 }')"
        echo "${memoria_gib} GiB"
    fi
}

obter_processador_completo() {
    local modelo nucleos
    modelo="$(grep -i 'model name' /proc/cpuinfo 2>/dev/null | head -n1 | cut -d: -f2- | sed 's/^ //' || true)"
    if [[ -z "${modelo}" || "${modelo}" == "(null)" ]]; then
        modelo="$(lscpu 2>/dev/null | grep -i 'model name' | head -n1 | sed 's/.*: //' || true)"
    fi
    nucleos="$(nproc 2>/dev/null || echo "1")"
    echo "${modelo:-(null)} × ${nucleos}"
}

encurtar_nome_placa() {
    local nome="$1"
    nome="${nome//Corporation /}"
    nome="${nome//Technologies /}"
    nome="${nome//Micro Devices /}"
    nome="${nome%% (rev *}"
    echo "${nome}"
}

obter_placas_video() {
    local placas
    placas="$(lspci 2>/dev/null | grep -i -E 'vga|3d|display' | sed 's/.*: //' || true)"
    if [[ -z "${placas}" || "${placas}" == "(null)" ]]; then
        echo "(null)"
        echo "(null)"
        return
    fi
    placas="$(echo "${placas}" | while IFS= read -r linha; do encurtar_nome_placa "${linha}"; done)"

    local placa1 placa2
    placa1="$(echo "${placas}" | head -n1)"
    placa2="$(echo "${placas}" | sed -n '2p')"

    echo "${placa1}"
    if [[ -n "${placa2}" && "${placa2}" != "(null)" ]]; then
        echo "${placa2}"
    else
        echo "(null)"
    fi
}

obter_capacidade_disco() {
    local capacidade
    capacidade="$(df -h / 2>/dev/null | tail -n1 | awk '{print $2}' || true)"
    if [[ -z "${capacidade}" || "${capacidade}" == "(null)" ]]; then
        echo "(null)"
    else
        echo "${capacidade}"
    fi
}

obter_versao_firmware() {
    local firmware
    firmware="$(cat /sys/class/dmi/id/bios_version 2>/dev/null || true)"
    if [[ -z "${firmware}" || "${firmware}" == "(null)" ]]; then
        firmware="$(dmidecode -s bios-version 2>/dev/null | head -n1 || true)"
    fi
    echo "${firmware:-(null)}"
}

# ── Informações de software ───────────────────────────────────────

obter_nome_so() {
    obter_valor_arquivo /etc/os-release '^PRETTY_NAME='
}

obter_build_so() {
    obter_valor_arquivo /etc/os-release '^BUILD_ID='
}

obter_tipo_so() {
    local tipo
    tipo="$(uname -m 2>/dev/null || echo "(null)")"
    if [[ "${tipo}" == "x86_64" || "${tipo}" == "amd64" ]]; then
        echo "64-bit"
    elif [[ "${tipo}" == "i386" || "${tipo}" == "i686" ]]; then
        echo "32-bit"
    else
        echo "${tipo}"
    fi
}

obter_versao_gnome() {
    local gnome
    gnome="$(gnome-shell --version 2>/dev/null | sed 's/GNOME Shell //' || true)"
    if [[ -z "${gnome}" || "${gnome}" == "(null)" ]]; then
        gnome="$(dpkg -l gnome-shell 2>/dev/null | grep -i gnome-shell | awk '{print $3}' || true)"
    fi
    echo "${gnome:-(null)}"
}

obter_sistema_janelas() {
    local janelas sessao_id
    janelas="$(echo "${XDG_SESSION_TYPE:-}" 2>/dev/null || true)"
    if [[ -z "${janelas}" || "${janelas}" == "(null)" ]]; then
        sessao_id="$(loginctl 2>/dev/null | grep -i seat | head -n1 | awk '{print $1}' || true)"
        if [[ -n "${sessao_id}" ]]; then
            janelas="$(loginctl show-session "${sessao_id}" 2>/dev/null | grep '^Type=' | cut -d= -f2 || true)"
        fi
    fi
    echo "${janelas:-(null)}"
}

obter_versao_kernel() {
    uname -s -r 2>/dev/null || echo "(null)"
}

obter_tempo_ligado() {
    local segundos
    segundos="$(cat /proc/uptime 2>/dev/null | awk '{print $1}' || echo "0")"
    segundos="${segundos%.*}"
    if [[ -z "${segundos}" || "${segundos}" == "0" ]]; then
        echo "Indisponível"
        return
    fi
    local dias horas minutos
    dias=$((segundos / 86400))
    horas=$(( (segundos % 86400) / 3600 ))
    minutos=$(( (segundos % 3600) / 60 ))
    local partes=()
    if [ "$dias" -gt 0 ]; then
        if [ "$dias" -gt 1 ]; then
            partes+=("${dias} dias")
        else
            partes+=("${dias} dia")
        fi
    fi
    if [ "$horas" -gt 0 ]; then
        if [ "$horas" -gt 1 ]; then
            partes+=("${horas} horas")
        else
            partes+=("${horas} hora")
        fi
    fi
    if [ "$minutos" -gt 0 ] || [ ${#partes[@]} -eq 0 ]; then
        if [ "$minutos" -gt 1 ]; then
            partes+=("${minutos} minutos")
        else
            partes+=("${minutos} minuto")
        fi
    fi
    if [ ${#partes[@]} -gt 0 ]; then
        echo "${partes[*]}"
    else
        echo "0 minutos"
    fi
}

obter_data_atual() {
    date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || echo "(null)"
}

obter_status_ssh() {
    local resultado
    resultado="$(systemctl is-active ssh 2>/dev/null || true)"
    if [[ "${resultado}" == "active" ]]; then
        echo "Ativo"
        return
    fi
    resultado="$(systemctl is-active ssh.socket 2>/dev/null || true)"
    if [[ "${resultado}" == "active" ]]; then
        echo "Ativo"
    else
        echo "Inativo"
    fi
}

# ── Geração do relatório (JSON) ─────────────────────────────────────

gerar_relatorio() {
    local data_atual
    data_atual="$(obter_data_atual)"

    local modelo_hardware memoria processador placas_video placa1 placa2 capacidade_disco
    modelo_hardware="$(obter_modelo_hardware)"
    memoria="$(obter_memoria_gi)"
    processador="$(obter_processador_completo)"
    placas_video="$(obter_placas_video)"
    placa1="$(echo "${placas_video}" | head -n1)"
    placa2="$(echo "${placas_video}" | sed -n '2p')"
    capacidade_disco="$(obter_capacidade_disco)"

    local firmware nome_so build_so tipo_so gnome janelas kernel tempo_ligado ssh_status
    firmware="$(obter_versao_firmware)"
    nome_so="$(obter_nome_so)"
    build_so="$(obter_build_so)"
    tipo_so="$(obter_tipo_so)"
    gnome="$(obter_versao_gnome)"
    janelas="$(obter_sistema_janelas)"
    kernel="$(obter_versao_kernel)"
    tempo_ligado="$(obter_tempo_ligado)"
    ssh_status="$(obter_status_ssh)"

    # Serialização com jq garante escape correto de caracteres de controle (ADR-0002)
    jq -n \
        --arg date "${data_atual}" \
        --arg model "${modelo_hardware}" \
        --arg memory "${memoria}" \
        --arg processor "${processador}" \
        --arg graphics "${placa1}" \
        --arg graphics_1 "${placa2}" \
        --arg disk_capacity "${capacidade_disco}" \
        --arg firmware "${firmware}" \
        --arg os_name "${nome_so}" \
        --arg os_build "${build_so}" \
        --arg os_type "${tipo_so}" \
        --arg gnome_version "${gnome}" \
        --arg windowing_system "${janelas}" \
        --arg kernel_version "${kernel}" \
        --arg uptime "${tempo_ligado}" \
        --arg ssh "${ssh_status}" \
        '{
            report_details: {date_generated: $date},
            hardware: {
                model: $model,
                memory: $memory,
                processor: $processor,
                graphics: $graphics,
                graphics_1: $graphics_1,
                disk_capacity: $disk_capacity
            },
            software: {
                firmware_version: $firmware,
                os_name: $os_name,
                os_build: $os_build,
                os_type: $os_type,
                gnome_version: $gnome_version,
                windowing_system: $windowing_system,
                kernel_version: $kernel_version
            },
            system_info: {
                uptime: $uptime,
                ssh: $ssh
            }
        }'
}

# ── Execução ────────────────────────────────────────────────────────

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    gerar_relatorio
fi
