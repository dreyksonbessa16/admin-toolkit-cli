#!/usr/bin/env bash
#
# info-sistema.sh — Coleta informações do sistema (hardware e software)
# Implementa a função de "Visão geral" do Admin Toolkit CLI.
# Retorna informações estruturadas para exibição na TUI.

set -euo pipefail

# ── Funções auxiliares ──────────────────────────────────────────────

obter_valor_arquivo() {
    local arquivo="$1"
    local padrao="${2:-}"
    if [[ -f "${arquivo}" && -n "${padrao}" ]]; then
        grep -E "${padrao}" "${arquivo}" 2>/dev/null | head -n1 | cut -d= -f2- | tr -d '"' || echo "(null)"
    else
        echo "(null)"
    fi
}

obter_linha_comando() {
    local comando="$1"
    ${comando} 2>/dev/null | head -n1 || echo "(null)"
}

# ── Coleta de informações de hardware ───────────────────────────────

obter_modelo_hardware() {
    # Tenta várias fontes para o modelo de hardware
    local modelo
    modelo="$(cat /sys/class/dmi/id/product_name 2>/dev/null || true)"
    if [[ -z "${modelo}" || "${modelo}" == "(null)" ]]; then
        modelo="$(obter_linha_comando "dmidecode -s system-product-name 2>/dev/null")"
    fi
    if [[ -z "${modelo}" || "${modelo}" == "(null)" ]]; then
        modelo="$(obter_linha_comando "lshw -class system 2>/dev/null | grep -i product | head -n1 | sed 's/.*product: //'")"
    fi
    echo "${modelo:-(null)}"
}

obter_memoria() {
    local memoria
    memoria="$(free -h 2>/dev/null | grep -i mem | awk '{print $2}' || true)"
    if [[ -z "${memoria}" ]]; then
        memoria="$(grep -i MemTotal /proc/meminfo 2>/dev/null | awk '{print $2, $3}' || true)"
    fi
    echo "${memoria:-(null)}"
}

obter_processador() {
    local processador
    processador="$(obter_linha_comando "lscpu 2>/dev/null | grep -i 'model name' | head -n1 | sed 's/.*: //'")"
    if [[ -z "${processador}" || "${processador}" == "(null)" ]]; then
        processador="$(grep -i 'model name' /proc/cpuinfo 2>/dev/null | head -n1 | cut -d: -f2- | sed 's/^ //')"
    fi
    # Conta núcleos
    local nucleos
    nucleos="$(nproc 2>/dev/null || echo "1")"
    echo "${processador} × ${nucleos}"
}

obter_graficos() {
    local graficos
    graficos="$(obter_linha_comando "lspci 2>/dev/null | grep -i -E 'vga|3d|display' | head -n1 | sed 's/.*: //'")"
    local graficos_adicionais
    graficos_adicionais="$(obter_linha_comando "lspci 2>/dev/null | grep -i -E 'vga|3d|display' | sed -n '2p' | sed 's/.*: //'")"
    if [[ -n "${graficos_adicionais}" && "${graficos_adicionais}" != "(null)" ]]; then
        echo "${graficos}
${graficos_adicionais}"
    else
        echo "${graficos:-(null)}"
    fi
}

obter_capacidade_disco() {
    local capacidade
    capacidade="$(obter_linha_comando "lsblk -d -o SIZE 2>/dev/null | grep -v SIZE | head -n1")"
    if [[ -z "${capacidade}" || "${capacidade}" == "(null)" ]]; then
        capacidade="$(obter_linha_comando 'df -h / 2>/dev/null | tail -n1 | awk "{print \$2}"')"
    fi
    echo "${capacidade:-(null)}"
}

obter_versao_firmware() {
    local firmware
    firmware="$(cat /sys/class/dmi/id/bios_version 2>/dev/null || true)"
    if [[ -z "${firmware}" || "${firmware}" == "(null)" ]]; then
        firmware="$(obter_linha_comando "dmidecode -s bios-version 2>/dev/null")"
    fi
    echo "${firmware:-(null)}"
}

# ── Coleta de informações de software ───────────────────────────────

obter_nome_so() {
    obter_valor_arquivo /etc/os-release '^PRETTY_NAME='
}

obter_build_so() {
    obter_valor_arquivo /etc/os-release '^BUILD_ID=' || echo "(null)"
}

obter_tipo_so() {
    local tipo
    tipo="$(obter_valor_arquivo /etc/os-release '^ID=')"
    if [[ "${tipo}" == "(null)" ]]; then
        tipo="$(uname -s 2>/dev/null || echo "(null)")"
    fi
    echo "${tipo}"
}

obter_versao_gnome() {
    local gnome
    gnome="$(obter_linha_comando "gnome-shell --version 2>/dev/null | sed 's/GNOME Shell //'")"
    if [[ -z "${gnome}" || "${gnome}" == "(null)" ]]; then
        gnome="$(obter_linha_comando "dpkg -l gnome-shell 2>/dev/null | grep -i gnome-shell | awk '{print $3}'")"
    fi
    echo "${gnome:-(null)}"
}

obter_sistema_janelas() {
    local janelas
    janelas="$(echo "${XDG_SESSION_TYPE:-}" 2>/dev/null || true)"
    if [[ -z "${janelas}" || "${janelas}" == "(null)" ]]; then
        janelas="$(obter_linha_comando "loginctl show-session \$(loginctl | grep -i seat | head -n1 | awk '{print \$1}') 2>/dev/null | grep -i Type | cut -d= -f2")"
    fi
    echo "${janelas:-(null)}"
}

obter_versao_kernel() {
    uname -r 2>/dev/null || echo "(null)"
}

obter_data_atual() {
    date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || echo "(null)"
}

# ── Geração do relatório ────────────────────────────────────────────

gerar_relatorio() {
    local data_atual
    data_atual="$(obter_data_atual)"

    local modelo_hardware memoria processador graficos capacidade_disco
    modelo_hardware="$(obter_modelo_hardware)"
    memoria="$(obter_memoria)"
    processador="$(obter_processador)"
    graficos="$(obter_graficos)"
    capacidade_disco="$(obter_capacidade_disco)"

    local firmware nome_so build_so tipo_so gnome janelas kernel
    firmware="$(obter_versao_firmware)"
    nome_so="$(obter_nome_so)"
    build_so="$(obter_build_so)"
    tipo_so="$(obter_tipo_so)"
    gnome="$(obter_versao_gnome)"
    janelas="$(obter_sistema_janelas)"
    kernel="$(obter_versao_kernel)"

    cat <<EOF
# System Details Report
---

## Report details
- **Date generated:**                              ${data_atual}

## Hardware Information:
- **Hardware Model:**                              ${modelo_hardware}
- **Memory:**                                      ${memoria}
- **Processor:**                                   ${processador}
- **Graphics:**                                    ${graficos}
- **Disk Capacity:**                               ${capacidade_disco}

## Software Information:
- **Firmware Version:**                            ${firmware}
- **OS Name:**                                     ${nome_so}
- **OS Build:**                                    ${build_so}
- **OS Type:**                                     ${tipo_so}
- **GNOME Version:**                               ${gnome}
- **Windowing System:**                            ${janelas}
- **Kernel Version:**                              ${kernel}
EOF
}

# ── Execução ────────────────────────────────────────────────────────

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    gerar_relatorio
fi
