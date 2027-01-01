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
import time
from typing import Optional

from pathlib import Path
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Header, Footer, Static
from textual.events import Key

from ui.screens.inicial import TelaInicial

# Tempo padrão de inatividade antes do encerramento (15 minutos).
TEMPO_LIMITE_INATIVIDADE = 15 * 60  # segundos
# Tempo antes do encerramento para exibir aviso (1 minuto).
TEMPO_AVISO_INATIVIDADE = 60  # segundos
# Intervalo de verificação da inatividade (30 segundos).
INTERVALO_VERIFICACAO_INATIVIDADE = 30  # segundos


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
        self._ultima_atividade: Optional[float] = None
        self._timer_idle = None
        self._aviso_exibido = False

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Container(
            Static("ATK carregando...", id="status"),
            id="principal",
        )
        yield Footer()

    def on_mount(self) -> None:
        """Ao montar, muda para a tela inicial e inicia o controle de inatividade."""
        self.push_screen(TelaInicial())
        self._registrar_atividade()
        self._timer_idle = self.set_interval(
            INTERVALO_VERIFICACAO_INATIVIDADE, self._verificar_inatividade
        )

    def _registrar_atividade(self) -> None:
        """Registra uma interação real do usuário, reiniciando o contador de inatividade."""
        self._ultima_atividade = time.monotonic()
        self._aviso_exibido = False

    def _verificar_inatividade(self) -> None:
        """Verifica se o tempo de inatividade excedeu o limite e encerra se necessário."""
        if self._ultima_atividade is None:
            return

        tempo_ocioso = time.monotonic() - self._ultima_atividade

        if tempo_ocioso >= TEMPO_LIMITE_INATIVIDADE:
            duracao = int(tempo_ocioso)
            self.notify(
                f"Sessão encerrada por inatividade ({duracao}s sem interação)",
                severity="error",
                timeout=5,
            )
            self.exit()
            return

        if (
            not self._aviso_exibido
            and tempo_ocioso >= TEMPO_LIMITE_INATIVIDADE - TEMPO_AVISO_INATIVIDADE
        ):
            segundos_restantes = int(
                TEMPO_LIMITE_INATIVIDADE - tempo_ocioso
            )
            self.notify(
                f"Sessão será encerrada por inatividade em {segundos_restantes}s",
                severity="warning",
                timeout=10,
            )
            self._aviso_exibido = True

    def on_key(self, event: Key) -> None:
        """Registra atividade apenas em pressionamento real de teclas."""
        self._registrar_atividade()

    def action_sair(self) -> None:
        """Encerra a aplicação de forma controlada."""
        if self._timer_idle is not None:
            self._timer_idle.stop()
        self.exit()

    def executar_comando_bash(self, script: str, *args: str) -> subprocess.CompletedProcess:
        """Chama um script Bash por subprocesso, passando argumentos como array.

        Nunca monta comandos por concatenação de strings. Cada argumento permanece
        separado, inclusive quando contém espaços ou caracteres especiais.

        Exemplo de uso na interface:
            resultado = self.executar_comando_bash("dispatcher.sh", "listar")
            if resultado.returncode != 0:
                self.notify(f"Erro: {resultado.stderr}", severity="error")
        """
        project_root = os.environ.get("ATK_PROJECT_ROOT", ".")
        caminho_script = os.path.join(project_root, "src", "core", script)

        if not os.path.isfile(caminho_script):
            self.notify(
                f"Script '{script}' não encontrado em {caminho_script}",
                severity="error",
                timeout=5,
            )
            raise FileNotFoundError(f"Script não encontrado: {caminho_script}")

        ambiente = os.environ.copy()
        ambiente["ATK_SESSION_ID"] = self.session_id
        ambiente["ATK_LOG_FILE"] = self.log_file
        ambiente["ATK_EXECUTION_MODE"] = self.execution_mode

        resultado = subprocess.run(
            [caminho_script, *args],
            capture_output=True,
            text=True,
            check=False,
            env=ambiente,
        )

        # Tratamento explícito do código de saída do subprocesso.
        if resultado.returncode != 0:
            self.notify(
                f"Comando '{script}' falhou (código {resultado.returncode})",
                severity="error",
                timeout=5,
            )

        return resultado


def main() -> None:
    """Ponto de entrada da interface."""
    app = AtkApp()
    app.run()


if __name__ == "__main__":
    main()
