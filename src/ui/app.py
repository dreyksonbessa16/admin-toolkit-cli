#!/usr/bin/env python3
"""Admin Toolkit — TUI em Python com Textual.

Reproduz fielmente o layout especificado:
- Tema escuro fixo (#101820)
- Painel esquerdo: menu com navegação ↑↓
- Painel direito: informações do sistema
- Rodapé com atalhos
- Sem Header/Footer padrão do Textual
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import OptionList, Static

# ── Dados do sistema ──────────────────────────────────────────────


def get_hostname() -> str:
    return socket.gethostname()


def get_os() -> str:
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except Exception:
        pass
    return "Desconhecido"


def get_memory() -> str:
    try:
        import psutil
        ram = psutil.virtual_memory().total / (1024 ** 3)
        return f"{ram:.1f} GB"
    except Exception:
        return "Indisponível"


def get_ssh_status() -> tuple[str, str]:
    """Retorna (texto, cor_hex) para o status SSH."""
    try:
        result = subprocess.run(
            ["systemctl", "is-active", "ssh"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if result.returncode == 0 and result.stdout.strip() == "active":
            return "Ativo", "#65D6AD"
        return "Inativo", "#FF5555"
    except Exception:
        return "Indisponível", "#FF5555"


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
                Static(f"SERVER: {get_hostname()}", id="servidor"),
                id="cabecalho",
            ),
            # Linha horizontal
            Static("━" * 100, id="linha1"),
            # Corpo: dois painéis lado a lado
            Horizontal(
                Vertical(
                    Static("MENU", id="titulo_menu", classes="titulo_painel"),
                    OptionList(*MENU_ITENS, id="menu_opcoes"),
                    id="painel_esquerdo",
                ),
                Vertical(
                    Static("INFORMAÇÕES", id="titulo_info", classes="titulo_painel"),
                    Static(id="info_conteudo"),
                    id="painel_direito",
                ),
                id="corpo",
            ),
            # Linha horizontal
            Static("━" * 100, id="linha2"),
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
            resultado = self.executar_comando_bash("dispatcher.sh", "info-sistema")
            if resultado.returncode == 0:
                relatorio = resultado.stdout.strip()
                conteudo.update(relatorio)
            else:
                conteudo.update(
                    f"[bold #FF5555]Erro ao carregar informações do sistema[/]\n\n"
                    f"Código de saída: {resultado.returncode}\n"
                    f"{resultado.stderr.strip()}"
                )
        else:
            conteudo.update(
                f"[bold #EDEDED]{item.upper()}[/]\n\nEm construção"
            )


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
