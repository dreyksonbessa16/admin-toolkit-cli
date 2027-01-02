#!/usr/bin/env python3
"""Admin Toolkit — TUI em Python com Textual.

Layout conforme especificação:
- Tema escuro fixo (#101820)
- Destaque #65D6AD, bordas #3D4D5C, textos em pt-BR
- Menu à esquerda (26 colunas fixas) com navegação ↑↓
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

from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import OptionList, Static, Rule

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# ── Cores ───────────────────────────────────────────────────────────

COR_DESTAQUE = "#65D6AD"
COR_BORDA = "#3D4D5C"
COR_BORDA_FOCO = "#3A8A74"
COR_TEXTO_SECUNDARIO = "#8A98A6"
COR_VALOR = "#D8DEE3"
COR_VERDE = "#65D6AD"
COR_AMARELO = "#E5C07B"
COR_VERMELHO = "#E06C75"
COR_TRILHO = "#24313D"
COR_CARTAO = "#131E28"
COR_FUNDO = "#101820"

# Mantido para retrocompatibilidade com testes existentes
TEMPO_LIMITE_INATIVIDADE = 15 * 60
TEMPO_AVISO_INATIVIDADE = 60


def escape_markup(texto: str) -> str:
    """Escapa colchetes para evitar interpretação como tags Rich."""
    return texto.replace("[", "\\[").replace("]", "\\]")


# ── MENU ────────────────────────────────────────────────────────────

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
    """Retorna (texto, cor) para o status SSH.
    Considera ativo se ssh.service OU ssh.socket estiver ativo."""
    try:
        resultado = subprocess.run(
            ["systemctl", "is-active", "ssh"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if resultado.returncode == 0 and resultado.stdout.strip() == "active":
            return "Ativo", COR_VERDE
    except Exception:
        pass
    try:
        resultado = subprocess.run(
            ["systemctl", "is-active", "ssh.socket"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if resultado.returncode == 0 and resultado.stdout.strip() == "active":
            return "Ativo", COR_VERDE
    except Exception:
        pass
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
                    nome = linha.split(":", 1)[1].strip()
                    nome = nome.replace("CPU @ ", " @ ")
                    return nome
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
                    nome = partes[2].strip()
                    nome = nome.replace("Corporation ", "")
                    nome = nome.replace("Technologies ", "")
                    nome = nome.replace("Micro Devices ", "")
                    return nome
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


def barra_uso(percentual: float, largura: int = 24) -> str:
    """Retorna uma barra de uso como string pura (sem colchetes de markup)."""
    preenchidos = int(largura * percentual / 100)
    preenchidos = max(0, min(largura, preenchidos))
    cor = cor_por_percentual(percentual)
    cheio = "━" * preenchidos
    vazio = "━" * (largura - preenchidos)
    # Escapa colchetes para evitar interpretação como tags Rich
    cheio_esc = cheio.replace("[", "\\[").replace("]", "\\]")
    vazio_esc = vazio.replace("[", "\\[").replace("]", "\\]")
    return f"[{cor}]{cheio_esc}[/]{vazio_esc} {percentual:.0f}%"


class AdminToolkitApp(App[None]):
    """Aplicação principal do Admin Toolkit."""

    CSS_PATH = "app.tcss"

    def __init__(self) -> None:
        super().__init__()
        self.session_id = os.environ.get("ATK_SESSION_ID", "desconhecida")
        self.log_file = os.environ.get("ATK_LOG_FILE", "desconhecido")
        self.execution_mode = os.environ.get("ATK_EXECUTION_MODE", "tui")
        self.selected_index = 0
        self._timer_idle = None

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
        self._atualizar_menu_selecao()
        menu = self.query_one("#menu_opcoes", OptionList)
        menu.highlighted = self.selected_index
        self._timer_idle = self.set_interval(2.0, self._atualizar_info)

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        self.selected_index = event.option_index
        self._atualizar_menu_selecao()
        self._atualizar_info()

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        self.selected_index = event.option_index
        self._atualizar_menu_selecao()
        self._atualizar_info()

    def on_key(self, event) -> None:
        if event.key == "q":
            self.exit()
        elif event.key in ("up", "down"):
            event.stop()

    def _atualizar_menu_selecao(self) -> None:
        """Atualiza o prefixo '› ' no item selecionado do menu."""
        menu = self.query_one("#menu_opcoes", OptionList)
        novas_opcoes = []
        for i, item in enumerate(MENU_ITENS):
            if i == self.selected_index:
                novas_opcoes.append(f"›  {item}")
            else:
                novas_opcoes.append(f"   {item}")
        menu.clear_options()
        menu.add_options(novas_opcoes)
        menu.highlighted = self.selected_index

    def _atualizar_info(self) -> None:
        item = MENU_ITENS[self.selected_index]
        conteudo = self.query_one("#info_conteudo", Static)

        if item == "Visão geral":
            conteudo.update(self._montar_relatorio())
        else:
            conteudo.update(
                f"[bold {COR_DESTAQUE}]{item.upper()}[/]\n\nEm construção"
            )

    def _montar_relatorio(self) -> Text:
        """Monta o relatório de sistema com as seções HARDWARE e SOFTWARE."""

        # ── Coleta de dados ──────────────────────────────────────

        nome_so = ler_linha_arquivo("/etc/os-release", "PRETTY_NAME=")
        if not nome_so:
            nome_so = "Indisponível"

        try:
            resultado_kernel = subprocess.run(
                ["uname", "-r"], capture_output=True, text=True, timeout=3
            )
            kernel = resultado_kernel.stdout.strip() or "Indisponível"
        except Exception:
            kernel = "Indisponível"

        # Tempo ligado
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
            tempo_ligado = " ".join(partes) if partes else "0 minutos"
        except Exception:
            tempo_ligado = "Indisponível"

        # SSH
        try:
            resultado_ssh = subprocess.run(
                ["systemctl", "is-active", "ssh"],
                capture_output=True,
                text=True,
                timeout=3,
            )
            if resultado_ssh.returncode == 0 and resultado_ssh.stdout.strip() == "active":
                ssh_texto = "Ativo"
                ssh_cor = COR_VERDE
            else:
                ssh_texto = "Inativo"
                ssh_cor = COR_VERMELHO
        except Exception:
            ssh_texto = "Indisponível"
            ssh_cor = COR_VERMELHO

        # Modelo de hardware
        try:
            with open("/sys/class/dmi/id/product_name", "r") as f:
                modelo_hardware = f.read().strip() or "Indisponível"
        except Exception:
            modelo_hardware = "Indisponível"

        # Processador
        try:
            with open("/proc/cpuinfo", "r") as f:
                for linha in f:
                    if linha.startswith("model name"):
                        processador_nome = linha.split(":", 1)[1].strip()
                        processador_nome = processador_nome.replace("CPU @ ", " @ ")
                        break
                else:
                    processador_nome = "Indisponível"
        except Exception:
            processador_nome = "Indisponível"

        try:
            import os as _os
            nucleos = _os.cpu_count() or 1
        except Exception:
            nucleos = 1
        processador_completo = f"{processador_nome} × {nucleos}"

        # Memória
        try:
            import psutil
            memoria = psutil.virtual_memory()
            usado_gb = memoria.used / (1024 ** 3)
            total_gb = memoria.total / (1024 ** 3)
            memoria_percentual = memoria.percent
            memoria_texto = f"{usado_gb:.1f} GB / {total_gb:.1f} GB"
        except Exception:
            memoria_texto = "Indisponível"
            memoria_percentual = 0.0

        # Placa de vídeo (primeira)
        try:
            resultado_lspci = subprocess.run(
                ["lspci"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            placas_video = []
            for linha in resultado_lspci.stdout.splitlines():
                if any(
                    palavra in linha.lower()
                    for palavra in ["vga", "3d", "display"]
                ):
                    partes = linha.split(":", 2)
                    if len(partes) >= 3:
                        placas_video.append(partes[2].strip())
            placa_video_1 = placas_video[0] if len(placas_video) >= 1 else "Indisponível"
            placa_video_2 = placas_video[1] if len(placas_video) >= 2 else "Indisponível"
        except Exception:
            placa_video_1 = "Indisponível"
            placa_video_2 = "Indisponível"

        # Disco
        try:
            uso = shutil.disk_usage("/")
            usado_gb = uso.used / (1024 ** 3)
            total_gb = uso.total / (1024 ** 3)
            disco_percentual = (uso.used / uso.total) * 100
            disco_texto = f"{usado_gb:.1f} GB / {total_gb:.1f} GB"
        except Exception:
            disco_texto = "Indisponível"
            disco_percentual = 0.0

        # Firmware
        try:
            with open("/sys/class/dmi/id/bios_version", "r") as f:
                firmware = f.read().strip() or "Indisponível"
        except Exception:
            firmware = "Indisponível"

        # Build ID do SO
        build_so = ler_linha_arquivo("/etc/os-release", "BUILD_ID=")
        if not build_so:
            build_so = None

        # Tipo de SO (32-bit ou 64-bit)
        try:
            tipo_maquina = subprocess.run(
                ["uname", "-m"], capture_output=True, text=True, timeout=3
            ).stdout.strip()
            if tipo_maquina in ("x86_64", "amd64"):
                tipo_so_str = "64-bit"
            elif tipo_maquina in ("i386", "i686"):
                tipo_so_str = "32-bit"
            else:
                tipo_so_str = tipo_maquina or "Indisponível"
        except Exception:
            tipo_so_str = "Indisponível"

        # Versão do GNOME
        try:
            resultado_gnome = subprocess.run(
                ["gnome-shell", "--version"],
                capture_output=True,
                text=True,
                timeout=3,
            )
            gnome_versao = (
                resultado_gnome.stdout.strip().replace("GNOME Shell ", "")
                or "Indisponível"
            )
        except Exception:
            gnome_versao = "Indisponível"

        # Sistema de janelas
        janelas = os.environ.get("XDG_SESSION_TYPE", "") or "Indisponível"
        if janelas == "Indisponível":
            try:
                resultado_sessao = subprocess.run(
                    [
                        "loginctl",
                        "show-session",
                        "$(loginctl | grep -i seat | head -n1 | awk '{print $1}')",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=3,
                    shell=True,
                )
                for linha in resultado_sessao.stdout.splitlines():
                    if linha.startswith("Type="):
                        janelas = linha.split("=", 1)[1].strip()
                        break
            except Exception:
                pass
        if not janelas or janelas == "Indisponível":
            janelas = "Indisponível"

        # ── Monta o relatório com Text puro (sem markup) ──────────────────

        linhas: list[tuple[str, str]] = []  # (texto, estilo)

        def linha_dupla(rotulo: str, valor: str, cor_valor: str = COR_VALOR) -> None:
            """Adiciona uma linha de rótulo (22 chars) + valor."""
            rotulo_formatado = f"[#{COR_TEXTO_SECUNDARIO[1:]}]{rotulo:<22}[/]"
            valor_formatado = f"[{cor_valor[1:]}]{escape_markup(valor)}[/]"
            linhas.append((rotulo_formatado, f"#{COR_TEXTO_SECUNDARIO[1:]}"))
            linhas.append((valor_formatado, cor_valor))

        def linha_barra(valor: str, percentual: float) -> None:
            """Adiciona uma linha com barra de uso."""
            rotulo_formatado = f"[#{COR_TEXTO_SECUNDARIO[1:]}]{' ' * 22}[/]"
            barra = barra_uso(percentual)
            linhas.append((rotulo_formatado, f"#{COR_TEXTO_SECUNDARIO[1:]}"))
            linhas.append(("  ", COR_VALOR))
            linhas.append((valor, cor_valor))
            linhas.append(("  ", COR_VALOR))
            linhas.append((barra, cor_por_percentual(percentual)))

        # ── Seção HARDWARE ──────────────────────────────────────

        linhas.append((f"INFORMAÇÕES DE HARDWARE", f"bold {COR_DESTAQUE}"))
        linhas.append(("", ""))

        linhas.append((f"Modelo", f"#{COR_TEXTO_SECUNDARIO[1:]}"))
        linhas.append((escape_markup(modelo_hardware), COR_VALOR))
        if memoria_percentual > 0:
            linhas.append((escape_markup(memoria_texto), COR_VALOR))
            linhas.append((f"  {barra_uso(memoria_percentual)}", cor_por_percentual(memoria_percentual)))
        linhas.append((processador_completo, COR_VALOR))
        linhas.append((placa_video_1, COR_VALOR))
        if placa_video_2 != "Indisponível":
            linhas.append((placa_video_2, COR_VALOR))
        linhas.append((disco_texto, COR_VALOR))
        if disco_percentual > 0:
            linhas.append((barra_uso(disco_percentual), cor_por_percentual(disco_percentual)))
        linhas.append(("", ""))

        # ── Seção SOFTWARE ──────────────────────────────────────

        linhas.append((f"INFORMAÇÕES DE SOFTWARE", f"bold {COR_DESTAQUE}"))
        linhas.append(("", ""))

        linhas.append((firmware, COR_VALOR))
        linhas.append((nome_so, COR_VALOR))
        if build_so:
            linhas.append((build_so, COR_VALOR))
        linhas.append((tipo_so_str, COR_VALOR))
        linhas.append((gnome_versao, COR_VALOR))
        linhas.append((janelas, COR_VALOR))
        linhas.append((tempo_ligado, COR_VALOR))
        linhas.append((f"● {ssh_texto}", ssh_cor))

        # Junta todas as linhas em um único objeto Text
        resultado = Text()
        primeira = True
        for linha_texto, estilo in linhas:
            if not primeira:
                resultado.append("\n")
            primeira = False
            if estilo:
                resultado.append(linha_texto, style=estilo)
            else:
                resultado.append(linha_texto)

        return resultado


def main() -> None:
    app = AdminToolkitApp()
    app.run()


# Alias para retrocompatibilidade com testes existentes
AtkApp = AdminToolkitApp


if __name__ == "__main__":
    main()