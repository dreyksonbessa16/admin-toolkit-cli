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
COR_FUNDO = "#101820"


def escape_markup(texto: str) -> str:
    """Escapa colchetes para evitar interpretação como tags Rich."""
    return texto.replace("[", "\\[").replace("]", "\\]")


def _esc(texto: str) -> str:
    return escape_markup(texto)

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


def barra_uso(percentual: float, largura: int = 24) -> str:
    """Retorna uma barra de uso com caracteres ━ e trilho #24313D."""
    preenchidos = int(largura * percentual / 100)
    preenchidos = max(0, min(largura, preenchidos))
    cor = cor_por_percentual(percentual)
    cheio = "━" * preenchidos
    vazio = "━" * (largura - preenchidos)
    return f"[{cor}]{cheio}[/]{vazio} {percentual:.0f}%"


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
        self._atualizar_menu_selecao()
        menu = self.query_one("#menu_opcoes", OptionList)
        menu.highlighted = self.selected_index

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        self.selected_index = event.option_index
        self._atualizar_menu_selecao()
        self._atualizar_info()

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

    def on_key(self, event) -> None:
        if event.key == "q":
            self.exit()
        elif event.key in ("up", "down"):
            event.stop()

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
                    p in linha.lower()
                    for p in ["vga", "3d", "display"]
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

        # ── Monta o relatório com Text do Rich ────────────────────

        # Escapa colchetes em todos os valores para evitar problemas com Rich
        def esc(s: str) -> str:
            return escape_markup(s)

        resultado = Text()
        primeira = True

        def add(texto: str, estilo: str = "") -> None:
            nonlocal primeira
            if primeira:
                primeira = False
            else:
                resultado.append("\n")
            if estilo:
                resultado.append(texto, style=estilo)
            else:
                resultado.append(texto)

        # Seção HARDWARE
        add("INFORMAÇÕES DE HARDWARE", f"bold {COR_DESTAQUE}")
        add("")

        add(f"[{COR_TEXTO_SECUNDARIO[1:]}]Modelo[/]  [{COR_VALOR[1:]}]{esc(modelo_hardware)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Memória[/]  [{COR_VALOR[1:]}]{esc(memoria_texto)}[/]")
        if memoria_percentual > 0:
            add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]{' ' * 22}[/]  {barra_uso(memoria_percentual)}")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Processador[/]  [{COR_VALOR[1:]}]{esc(processador_completo)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Placa de vídeo[/]  [{COR_VALOR[1:]}]{esc(placa_video_1)}[/]")
        if placa_video_2 != "Indisponível":
            add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]{' ' * 22}[/]  [{COR_VALOR[1:]}]{esc(placa_video_2)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Disco[/]  [{COR_VALOR[1:]}]{esc(disco_texto)}[/]")
        if disco_percentual > 0:
            add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]{' ' * 22}[/]  {barra_uso(disco_percentual)}")
        add("")

        # Seção SOFTWARE
        add(f"INFORMAÇÕES DE SOFTWARE", f"bold {COR_DESTAQUE}")
        add("")

        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Firmware[/]  [{COR_VALOR[1:]}]{esc(firmware)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Sistema operacional[/]  [{COR_VALOR[1:]}]{esc(nome_so)}[/]")
        if build_so:
            add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Build[/]  [{COR_VALOR[1:]}]{esc(build_so)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Tipo[/]  [{COR_VALOR[1:]}]{esc(tipo_so_str)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]GNOME[/]  [{COR_VALOR[1:]}]{esc(gnome_versao)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Sessão[/]  [{COR_VALOR[1:]}]{esc(janelas)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]Tempo ligado[/]  [{COR_VALOR[1:]}]{esc(tempo_ligado)}[/]")
        add(f"[#{COR_TEXTO_SECUNDARIO[1:]}]SSH[/]  [{ssh_cor[1:]}]● {ssh_texto}[/]")

        return resultado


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

