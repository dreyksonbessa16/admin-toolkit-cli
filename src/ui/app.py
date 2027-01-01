#!/usr/bin/env python3
"""Admin Toolkit — TUI em Python com Textual.

Layout conforme especificação:
- Tema escuro fixo (#101820)
- Destaque #65D6AD, bordas #3D4D5C, textos em pt-BR
- Menu à esquerda (28 colunas fixas) com navegação ↑↓
- Painel de informações à direita (1fr) com rolagem vertical
- Cabeçalho e rodapé alinhados às bordas externas dos painéis
- Sem Header/Footer padrão do Textual
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from typing import Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import OptionList, Static, Rule, Label

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# ── Cores ───────────────────────────────────────────────────────────

COR_DESTAQUE = "#65D6AD"
COR_BORDA = "#3D4D5C"
COR_BORDA_FOCO = "#3A8A74"
COR_TEXTO_SECUNDARIO = "#8A98A6"
COR_VALOR = "#D8DEE3"
COR_VERDE = "#00FF00"
COR_AMARELO = "#FFFF00"
COR_VERMELHO = "#FF0000"
COR_FUNDO = "#101820"

# ── MENU ────────────────────────────────────────────────────────────

# Mantido para retrocompatibilidade com testes existentes
TEMPO_LIMITE_INATIVIDADE = 15 * 60
TEMPO_AVISO_INATIVIDADE = 60

MENU_ITENS = [
    "Visão geral",
    "Atualizações",
    "Firewall",
    "VPN",
    "Docker",
    "Serviços",
    "Logs",
]


def largura_terminal() -> int:
    """Retorna a largura atual do terminal em colunas."""
    try:
        return shutil.get_terminal_size().columns
    except Exception:
        return 80


# ── Coleta de informações do sistema ────────────────────────────────


def ler_linha_arquivo(caminho: str, padrao: str) -> str:
    """Lê uma linha de arquivo que começa com o padrão especificado."""
    try:
        with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
            for linha in f:
                if linha.startswith(padrao):
                    return linha.split("=", 1)[1].strip().strip('"')
    except Exception:
        pass
    return "Indisponível"


def obter_nome_so() -> str:
    return ler_linha_arquivo("/etc/os-release", "PRETTY_NAME=")


def obter_versao_kernel() -> str:
    try:
        import subprocess as _sp
        resultado = _sp.run(["uname", "-r"], capture_output=True, text=True, timeout=3)
        return resultado.stdout.strip() or "Indisponível"
    except Exception:
        return "Indisponível"


def obter_tempo_ligado() -> str:
    """Retorna o tempo de atividade do sistema em formato legível."""
    try:
        with open("/proc/uptime", "r") as f:
            segundos = float(f.read().split()[0])
        dias = int(segundos // 86400)
        horas = int((segundos % 86400) // 3600)
        minutos = int((segundos % 3600) // 60)
        partes = []
        if dias > 0:
            partes.append(f"{dias} dia{'s' if dias > 1 else ''}")
        if horas > 0:
            partes.append(f"{horas} hora{'s' if horas > 1 else ''}")
        if minutos > 0 or not partes:
            partes.append(f"{minutos} minuto{'s' if minutos > 1 else ''}")
        return " ".join(partes) if partes else "0 minutos"
    except Exception:
        return "Indisponível"


def obter_status_ssh() -> tuple[str, str]:
    """Retorna (texto, cor) para o status SSH."""
    try:
        resultado = subprocess.run(
            ["systemctl", "is-active", "ssh"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if resultado.returncode == 0 and resultado.stdout.strip() == "active":
            return "Ativo", COR_VERDE
        return "Inativo", COR_VERMELHO
    except Exception:
        return "Indisponível", COR_VERMELHO


def obter_modelo_hardware() -> str:
    try:
        with open("/sys/class/dmi/id/product_name", "r") as f:
            return f.read().strip() or "Indisponível"
    except Exception:
        return "Indisponível"


def obter_processador() -> str:
    try:
        with open("/proc/cpuinfo", "r") as f:
            for linha in f:
                if linha.startswith("model name"):
                    return linha.split(":", 1)[1].strip()
    except Exception:
        pass
    return "Indisponível"


def obter_numero_nucleos() -> int:
    try:
        import os as _os
        return _os.cpu_count() or 1
    except Exception:
        return 1


def obter_memoria() -> tuple[str, float]:
    """Retorna (texto_formatado, percentual_uso)."""
    try:
        import psutil
        memoria = psutil.virtual_memory()
        total_gb = memoria.total / (1024 ** 3)
        usado_gb = memoria.used / (1024 ** 3)
        percentual = memoria.percent
        texto = f"{usado_gb:.1f} GB / {total_gb:.1f} GB"
        return texto, percentual
    except Exception:
        return "Indisponível", 0.0


def obter_disco() -> tuple[str, float]:
    """Retorna (texto_formatado, percentual_uso) para o disco raiz."""
    try:
        uso = shutil.disk_usage("/")
        total_gb = uso.total / (1024 ** 3)
        usado_gb = uso.used / (1024 ** 3)
        percentual = (uso.used / uso.total) * 100
        texto = f"{usado_gb:.1f} GB / {total_gb:.1f} GB"
        return texto, percentual
    except Exception:
        return "Indisponível", 0.0


def obter_placa_video() -> str:
    try:
        resultado = subprocess.run(
            ["lspci"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        for linha in resultado.stdout.splitlines():
            if any(palavra in linha.lower() for palavra in ["vga", "3d", "display"]):
                partes = linha.split(":", 2)
                if len(partes) >= 3:
                    return partes[2].strip()
    except Exception:
        pass
    return "Indisponível"


def cor_por_percentual(percentual: float) -> str:
    """Retorna cor hexadecimal baseada no percentual de uso."""
    if percentual <= 70:
        return COR_VERDE
    if percentual <= 90:
        return COR_AMARELO
    return COR_VERMELHO


def barra_uso(percentual: float, largura: int = 20) -> str:
    """Retorna uma barra de uso simples com caracteres."""
    preenchidos = int(largura * percentual / 100)
    preenchidos = max(0, min(largura, preenchidos))
    cor = cor_por_percentual(percentual)
    cheio = "█" * preenchidos
    vazio = "░" * (largura - preenchidos)
    return f"[{cor}]{cheio}[/]{vazio} {percentual:.0f}%"


def obter_informacoes_sistema() -> dict:
    """Coleta todas as informações do sistema em um dicionário."""
    return {
        "sistema_operacional": obter_nome_so(),
        "kernel": obter_versao_kernel(),
        "tempo_ligado": obter_tempo_ligado(),
        "ssh_texto": obter_status_ssh()[0],
        "ssh_cor": obter_status_ssh()[1],
        "modelo_hardware": obter_modelo_hardware(),
        "processador": f"{obter_processador()} × {obter_numero_nucleos()}",
        "memoria_texto": obter_memoria()[0],
        "memoria_percentual": obter_memoria()[1],
        "placa_video": obter_placa_video(),
        "disco_texto": obter_disco()[0],
        "disco_percentual": obter_disco()[1],
    }


class AdminToolkitApp(App[None]):
    """Aplicação principal do Admin Toolkit."""

    CSS_PATH = "app.tcss"

    def __init__(self) -> None:
        super().__init__()
        self.selected_index = 0
        self.session_id = os.environ.get("ATK_SESSION_ID", "desconhecida")
        self.log_file = os.environ.get("ATK_LOG_FILE", "desconhecido")
        self.execution_mode = os.environ.get("ATK_EXECUTION_MODE", "tui")

    def compose(self) -> ComposeResult:
        yield Container(
            # Cabeçalho
            Horizontal(
                Static("ADMIN TOOLKIT", id="titulo"),
                Static(f"SERVER: {socket.gethostname()}", id="servidor"),
                id="cabecalho",
            ),
            # Linha horizontal superior
            Rule(id="linha_superior", line_style="heavy"),
            # Corpo: menu à esquerda, informações à direita
            Horizontal(
                Vertical(
                    OptionList(*MENU_ITENS, id="menu_opcoes"),
                    id="painel_esquerdo",
                ),
                Vertical(
                    ScrollableContainer(
                        Static(id="info_conteudo"),
                        id="container_info",
                    ),
                    id="painel_direito",
                ),
                id="corpo",
            ),
            # Linha horizontal inferior
            Rule(id="linha_inferior", line_style="heavy"),
            # Rodapé
            Static("↑↓ Navegar  •  ENTER Selecionar  •  Q Sair", id="rodape"),
            id="container_principal",
        )

    def on_mount(self) -> None:
        self._atualizar_info()
        menu = self.query_one("#menu_opcoes", OptionList)
        menu.highlighted = self.selected_index

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        self.selected_index = event.option_index
        self._atualizar_info()

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        self.selected_index = event.option_index
        self._atualizar_info()

    def on_key(self, event) -> None:
        if event.key == "q":
            self.exit()
        elif event.key in ("up", "down"):
            event.stop()

    def _atualizar_info(self) -> None:
        item = MENU_ITENS[self.selected_index]
        conteudo = self.query_one("#info_conteudo", Static)

        if item == "Visão geral":
            info = obter_informacoes_sistema()
            conteudo.update(self._montar_relatorio(info))
        else:
            conteudo.update(
                f"[bold {COR_DESTAQUE}]{item.upper()}[/]\n\nEm construção"
            )

    def _montar_relatorio(self, info: dict) -> str:
        """Monta o relatório de sistema com duas seções e duas colunas."""
        linhas: list[str] = []

        # Seção SISTEMA
        linhas.append(f"[bold {COR_DESTAQUE}]SISTEMA[/]")
        linhas.append("")

        # Sistema operacional
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Sistema operacional[/]"
            f"  [{COR_VALOR[1:]}]{info['sistema_operacional']}[/]"
        )
        # Kernel
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Kernel[/]"
            f"  [{COR_VALOR[1:]}]{info['kernel']}[/]"
        )
        # Tempo ligado
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Tempo ligado[/]"
            f"  [{COR_VALOR[1:]}]{info['tempo_ligado']}[/]"
        )
        # SSH
        ssh_texto = info["ssh_texto"]
        ssh_cor = info["ssh_cor"]
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]SSH[/]"
            f"  [{ssh_cor[1:]}]● {ssh_texto}[/]"
        )
        linhas.append("")

        # Seção HARDWARE
        linhas.append(f"[bold {COR_DESTAQUE}]HARDWARE[/]")
        linhas.append("")

        # Modelo
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Modelo[/]"
            f"  [{COR_VALOR[1:]}]{info['modelo_hardware']}[/]"
        )
        # Processador
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Processador[/]"
            f"  [{COR_VALOR[1:]}]{info['processador']}[/]"
        )
        # Memória com barra
        mem_texto = info["memoria_texto"]
        mem_pct = info["memoria_percentual"]
        mem_barra = barra_uso(mem_pct)
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Memória[/]"
            f"  [{COR_VALOR[1:]}]{mem_texto}[/]\n"
            f"  [{COR_VALOR[1:]}]{mem_barra}[/]"
        )
        # Placa de vídeo
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Placa de vídeo[/]"
            f"  [{COR_VALOR[1:]}]{info['placa_video']}[/]"
        )
        # Disco com barra
        disco_texto = info["disco_texto"]
        disco_pct = info["disco_percentual"]
        disco_barra = barra_uso(disco_pct)
        linhas.append(
            f"[#{COR_TEXTO_SECUNDARIO[1:]}]Disco[/]"
            f"  [{COR_VALOR[1:]}]{disco_texto}[/]\n"
            f"  [{COR_VALOR[1:]}]{disco_barra}[/]"
        )

        return "\n".join(linhas)


    def executar_comando_bash(self, script: str, *args: str):
        """Executa um script Bash via subprocesso (retrocompatibilidade com testes)."""
        import subprocess
        import os

        project_root = os.environ.get("ATK_PROJECT_ROOT", ".")
        caminho_script = os.path.join(project_root, "src", "core", script)

        ambiente = os.environ.copy()
        ambiente["ATK_SESSION_ID"] = self.session_id
        ambiente["ATK_LOG_FILE"] = self.log_file
        ambiente["ATK_EXECUTION_MODE"] = self.execution_mode

        return subprocess.run(
            [caminho_script, *args],
            capture_output=True,
            text=True,
            check=False,
            env=ambiente,
        )


def main() -> None:
    app = AdminToolkitApp()
    app.run()


# Alias para retrocompatibilidade com testes existentes
AtkApp = AdminToolkitApp


if __name__ == "__main__":
    main()
