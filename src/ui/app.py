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

LARGURA_ROTULO = 22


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
        resultado = subprocess.run(["uname", "-r"], capture_output=True, text=True, timeout=3)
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
        if resultado.returncode in (0, 1, 3, 4):
            inativo_servico = True
        else:
            inativo_servico = False
    except Exception:
        inativo_servico = False

    try:
        resultado = subprocess.run(
            ["systemctl", "is-active", "ssh.socket"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if resultado.returncode == 0 and resultado.stdout.strip() == "active":
            return "Ativo", COR_VERDE
        if resultado.returncode in (0, 1, 3, 4):
            return "Inativo", COR_VERMELHO
    except Exception:
        pass

    return ("Inativo", COR_VERMELHO) if inativo_servico else ("Indisponível", COR_VERMELHO)


def ler_arquivo_dmi(nome: str) -> str:
    try:
        with open(f"/sys/class/dmi/id/{nome}", "r") as f:
            return f.read().strip()
    except Exception:
        return ""


def obter_modelo_hardware() -> str:
    """Retorna fabricante + modelo completo (ex.: Lenovo Lenovo IdeaPad S145-15IWL)."""
    fabricante = ler_arquivo_dmi("sys_vendor")
    if fabricante.isupper():
        fabricante = fabricante.capitalize()
    modelo = ler_arquivo_dmi("product_version") or ler_arquivo_dmi("product_name")
    resultado = f"{fabricante} {modelo}".strip()
    return resultado or "Indisponível"


def obter_processador() -> str:
    try:
        with open("/proc/cpuinfo", "r") as f:
            for linha in f:
                if linha.startswith("model name"):
                    nome = linha.split(":", 1)[1].strip()
                    return nome.replace(" CPU @ ", " @ ")
    except Exception:
        pass
    return "Indisponível"


def obter_numero_nucleos() -> int:
    try:
        return os.cpu_count() or 1
    except Exception:
        return 1


def encurtar_nome_gpu(nome: str) -> str:
    """Remove fabricantes verbosos e revisão dos nomes de placas de vídeo."""
    for trecho in ("Corporation ", "Technologies ", "Micro Devices "):
        nome = nome.replace(trecho, "")
    if " (rev " in nome:
        nome = nome.split(" (rev ", 1)[0]
    return nome.strip()


def obter_placas_video() -> list[str]:
    try:
        resultado = subprocess.run(["lspci"], capture_output=True, text=True, timeout=5)
        placas = []
        for linha in resultado.stdout.splitlines():
            if any(palavra in linha.lower() for palavra in ["vga", "3d", "display"]):
                partes = linha.split(":", 2)
                if len(partes) >= 3:
                    placas.append(encurtar_nome_gpu(partes[2].strip()))
        return placas
    except Exception:
        return []


def obter_placa_video() -> str:
    placas = obter_placas_video()
    return placas[0] if placas else "Indisponível"


def obter_memoria() -> tuple[str, float]:
    """Retorna (texto_formatado, percentual_uso)."""
    try:
        import psutil
        memoria = psutil.virtual_memory()
        total_gb = memoria.total / (1024 ** 3)
        usado_gb = memoria.used / (1024 ** 3)
        return f"{usado_gb:.1f} GB / {total_gb:.1f} GB", memoria.percent
    except Exception:
        return "Indisponível", 0.0


def obter_disco() -> tuple[str, float]:
    """Retorna (texto_formatado, percentual_uso) para o disco raiz."""
    try:
        uso = shutil.disk_usage("/")
        total_gb = uso.total / (1024 ** 3)
        usado_gb = uso.used / (1024 ** 3)
        percentual = (uso.used / uso.total) * 100
        return f"{usado_gb:.1f} GB / {total_gb:.1f} GB", percentual
    except Exception:
        return "Indisponível", 0.0


def obter_tipo_so() -> str:
    try:
        tipo_maquina = subprocess.run(
            ["uname", "-m"], capture_output=True, text=True, timeout=3
        ).stdout.strip()
        if tipo_maquina in ("x86_64", "amd64"):
            return "64-bit"
        if tipo_maquina in ("i386", "i686"):
            return "32-bit"
        return tipo_maquina or "Indisponível"
    except Exception:
        return "Indisponível"


def obter_gnome_versao() -> str:
    try:
        resultado = subprocess.run(
            ["gnome-shell", "--version"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        return resultado.stdout.strip().replace("GNOME Shell ", "") or "Indisponível"
    except Exception:
        return "Indisponível"


def obter_verificacao_kernel() -> str:
    try:
        resultado = subprocess.run(
            ["uname", "-s", "-r"], capture_output=True, text=True, timeout=3
        )
        return resultado.stdout.strip() or "Indisponível"
    except Exception:
        return "Indisponível"


def obter_sessao() -> str:
    sessao = os.environ.get("XDG_SESSION_TYPE", "") or "Indisponível"
    if sessao != "Indisponível":
        return sessao
    try:
        resultado_sessao = subprocess.run(
            ["loginctl", "show-session", "$(loginctl | grep -i seat | head -n1 | awk '{print $1}')"],
            capture_output=True,
            text=True,
            timeout=3,
            shell=True,
        )
        for linha in resultado_sessao.stdout.splitlines():
            if linha.startswith("Type="):
                return linha.split("=", 1)[1].strip() or "Indisponível"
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
    """Retorna uma barra de uso como string (com markup Rich)."""
    preenchidos = max(0, min(largura, int(largura * percentual / 100)))
    cor = cor_por_percentual(percentual)
    return f"[{cor[1:]}]{'━' * preenchidos}[/]{'━' * (largura - preenchidos)} {percentual:.0f}%"


def barra_uso_texto(percentual: float, largura: int = 24) -> Text:
    """Retorna uma barra de uso como objeto Text estilizado."""
    preenchidos = max(0, min(largura, int(largura * percentual / 100)))
    texto = Text()
    texto.append("━" * preenchidos, style=cor_por_percentual(percentual))
    texto.append("━" * (largura - preenchidos), style=COR_TRILHO)
    texto.append(f" {percentual:.0f}%", style=COR_TEXTO_SECUNDARIO)
    return texto


class AdminToolkitApp(App[None]):
    """Aplicação principal do Admin Toolkit."""

    CSS_PATH = "app.tcss"

    def __init__(self) -> None:
        super().__init__()
        self.session_id = os.environ.get("ATK_SESSION_ID", "desconhecida")
        self.log_file = os.environ.get("ATK_LOG_FILE", "desconhecido")
        self.execution_mode = os.environ.get("ATK_EXECUTION_MODE", "tui")
        self.selected_index = 0
        self._atualizando_menu = False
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
                    OptionList(
                        *(f"›  {item}" if i == 0 else f"   {item}" for i, item in enumerate(MENU_ITENS)),
                        id="menu_opcoes",
                    ),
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
            Static(
                f"[bold {COR_DESTAQUE}]↑↓[/] Navegar  •  "
                f"[bold {COR_DESTAQUE}]ENTER[/] Selecionar  •  "
                f"[bold {COR_DESTAQUE}]Q[/] / [bold {COR_DESTAQUE}]^C[/] Sair (quit)",
                id="rodape",
            ),
            id="container_principal",
        )

    def on_mount(self) -> None:
        self._atualizar_info()
        menu = self.query_one("#menu_opcoes", OptionList)
        menu.highlighted = self.selected_index

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        if self._atualizando_menu:
            return
        self.selected_index = event.option_index
        self._atualizar_menu_selecao()
        self._atualizar_info()

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if self._atualizando_menu:
            return
        self.selected_index = event.option_index
        self._atualizar_menu_selecao()
        self._atualizar_info()

    def on_key(self, event) -> None:
        if event.key == "q":
            self.exit()
        elif event.key in ("up", "down"):
            event.stop()

    def _atualizar_menu_selecao(self) -> None:
        """Atualiza o prefixo '› ' no item selecionado sem recriar as opções."""
        if self._atualizando_menu:
            return
        self._atualizando_menu = True
        try:
            menu = self.query_one("#menu_opcoes", OptionList)
            for i, item in enumerate(MENU_ITENS):
                if i == self.selected_index:
                    menu.replace_option_prompt_at_index(i, f"›  {item}")
                else:
                    menu.replace_option_prompt_at_index(i, f"   {item}")
            menu.highlighted = self.selected_index
        finally:
            self._atualizando_menu = False

    def _atualizar_info(self) -> None:
        if not self.is_mounted:
            return
        try:
            item = MENU_ITENS[self.selected_index]
            conteudo = self.query_one("#info_conteudo", Static)
        except Exception:
            return

        if item == "Visão geral":
            conteudo.update(self._montar_relatorio())
        else:
            conteudo.update(
                f"[bold {COR_DESTAQUE}]{item.upper()}[/]\n\nEm construção"
            )

    def executar_comando_bash(self, script: str, *args: str) -> subprocess.CompletedProcess:
        """Executa um script Bash do núcleo com as variáveis de sessão do ATK."""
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

    def _montar_relatorio(self) -> Text:
        """Monta o relatório de sistema com as seções HARDWARE e SOFTWARE."""
        linhas: list[Text] = []

        def nova_linha() -> Text:
            linha = Text()
            linhas.append(linha)
            return linha

        def linha_simples(texto: str = "", estilo: str = "") -> None:
            linha = nova_linha()
            if texto:
                linha.append(texto, style=estilo)

        def linha_dados(rotulo: str, valor: str, cor_valor: str = COR_VALOR) -> None:
            linha = nova_linha()
            linha.append(f"{rotulo:<{LARGURA_ROTULO}}", style=COR_TEXTO_SECUNDARIO)
            linha.append(valor, style=cor_valor)

        def linha_continuacao(valor: str, cor_valor: str = COR_VALOR) -> None:
            linha = nova_linha()
            linha.append(" " * (LARGURA_ROTULO + 2), style=COR_TEXTO_SECUNDARIO)
            linha.append(valor, style=cor_valor)

        def linha_barra(percentual: float) -> None:
            linha = nova_linha()
            linha.append(" " * (LARGURA_ROTULO + 2), style=COR_TEXTO_SECUNDARIO)
            linha.append_text(barra_uso_texto(percentual))

        # ── Coleta de dados ──────────────────────────────────────
        modelo_hardware = obter_modelo_hardware()
        memoria_texto, memoria_percentual = obter_memoria()
        processador = f"{obter_processador()} × {obter_numero_nucleos()}"
        placas_video = obter_placas_video()
        disco_texto, disco_percentual = obter_disco()

        try:
            with open("/sys/class/dmi/id/bios_version", "r") as f:
                firmware = f.read().strip() or "Indisponível"
        except Exception:
            firmware = "Indisponível"
        nome_so = obter_nome_so()
        build_so = ler_linha_arquivo("/etc/os-release", "BUILD_ID=")
        if build_so == "Indisponível":
            build_so = None
        tipo_so = obter_tipo_so()
        gnome_versao = obter_gnome_versao()
        sessao = obter_sessao()
        tempo_ligado = obter_tempo_ligado()
        ssh_texto, ssh_cor = obter_status_ssh()

        # ── Seção HARDWARE ──────────────────────────────────────
        linha_simples("INFORMAÇÕES DE HARDWARE", f"bold {COR_DESTAQUE}")
        linha_simples()

        linha_dados("Modelo", modelo_hardware)
        linha_dados("Memória", memoria_texto)
        if memoria_percentual > 0:
            linha_barra(memoria_percentual)
        linha_dados("Processador", processador)
        if placas_video:
            linha_dados("Placa de vídeo", placas_video[0])
            for gpu in placas_video[1:]:
                linha_continuacao(gpu)
        else:
            linha_dados("Placa de vídeo", "Indisponível")
        linha_dados("Disco", disco_texto)
        if disco_percentual > 0:
            linha_barra(disco_percentual)
        linha_simples()

        # ── Seção SOFTWARE ──────────────────────────────────────
        linha_simples("INFORMAÇÕES DE SOFTWARE", f"bold {COR_DESTAQUE}")
        linha_simples()

        linha_dados("Firmware", firmware)
        linha_dados("Sistema operacional", nome_so)
        if build_so:
            linha_dados("Build", build_so)
        linha_dados("Tipo", tipo_so)
        linha_dados("GNOME", gnome_versao)
        linha_dados("Sessão", sessao)
        linha_dados("Tempo ligado", tempo_ligado)
        linha_dados("SSH", f"● {ssh_texto}", ssh_cor)
        linha_dados("Verificação do kernel", obter_verificacao_kernel())

        resultado = Text()
        for i, linha in enumerate(linhas):
            if i:
                resultado.append("\n")
            resultado.append(linha)
        return resultado


def main() -> None:
    app = AdminToolkitApp()
    app.run()


# Alias para retrocompatibilidade com testes existentes
AtkApp = AdminToolkitApp


if __name__ == "__main__":
    main()
