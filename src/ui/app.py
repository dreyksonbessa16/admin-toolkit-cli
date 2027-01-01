"""Aplicação principal Textual — Admin Toolkit CLI (ATK).

Responsável exclusivamente pela camada de apresentação:
- Renderização da interface
- Navegação por teclado
- Gerenciamento de telas e componentes visuais
- Captura de interações
- Exibição de resultados e mensagens
- Encaminhamento de operações para o núcleo Bash

Não implementa regras de negócio nem reproduz funcionalidades do Bash.
"""

from __future__ import annotations

import os
import subprocess
import sys

from pathlib import Path
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Header, Footer, Static

from ui.screens.inicial import TelaInicial


class AtkApp(App[None]):
    """Aplicação principal Textual do ATK.

    Tema escuro com acentos em verde e turquesa.
    Layout adaptável ao tamanho do terminal.
    """

    CSS_PATH = str(Path(__file__).resolve().parent / "styles" / "app.css")

    BINDINGS = [
        ("ctrl+c", "sair", "Encerrar aplicação"),
        ("q", "sair", "Sair da aplicação"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.session_id = os.environ.get("ATK_SESSION_ID", "desconhecida")
        self.log_file = os.environ.get("ATK_LOG_FILE", "desconhecido")
        self.execution_mode = os.environ.get("ATK_EXECUTION_MODE", "tui")

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Container(
            Static("ATK carregando...", id="status"),
            id="principal",
        )
        yield Footer()

    def on_mount(self) -> None:
        """Ao montar, muda para a tela inicial."""
        self.push_screen(TelaInicial())

    def executar_comando_bash(self, script: str, *args: str) -> subprocess.CompletedProcess:
        """Chama um script Bash por subprocesso, passando argumentos como array.

        Nunca monta comandos por concatenação de strings.
        """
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

    def action_sair(self) -> None:
        """Encerra a aplicação de forma controlada."""
        self.exit()


def main() -> None:
    """Ponto de entrada da interface."""
    app = AtkApp()
    app.run()


if __name__ == "__main__":
    main()
