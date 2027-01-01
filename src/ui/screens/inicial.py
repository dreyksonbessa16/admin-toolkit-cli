"""Tela inicial do ATK.

Exibe a identificação da aplicação e uma apresentação simples da interface.
Não antecipa categorias, ferramentas ou funcionalidades ainda não definidas.

Suporta navegação por teclado:
- Setas: navegação
- Enter: selecionar ou confirmar
- Esc: voltar ou cancelar
- Q: sair da aplicação
- Tab: alternar áreas de interação
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container, Vertical
from textual.screen import Screen
from textual.widgets import Label


class TelaInicial(Screen):
    """Primeira tela da TUI. Exibe identificação da aplicação."""

    BINDINGS = [
        ("seta_cima", "navegar('cima')", "Navegar para cima"),
        ("seta_baixo", "navegar('baixo')", "Navegar para baixo"),
        ("enter", "selecionar", "Selecionar/confirmar"),
        ("escape", "voltar", "Voltar/cancelar"),
        ("q", "sair", "Sair da aplicação"),
        ("tab", "alternar_area", "Alternar área de interação"),
    ]

    CSS = """
    TelaInicial {
        align: center middle;
        background: $surface;
    }

    #titulo {
        text-align: center;
        text-style: bold;
        color: $success;
        margin-bottom: 1;
    }

    #subtitulo {
        text-align: center;
        color: $text-muted;
        margin-bottom: 2;
    }

    #descricao {
        text-align: center;
        width: 60;
        color: $text;
    }
    """

    def compose(self) -> ComposeResult:
        yield Container(
            Vertical(
                Label("ATK", id="titulo"),
                Label("Admin Toolkit CLI", id="subtitulo"),
                Label(
                    "Ferramenta de linha de comando para administração e "
                    "manutenção de servidores Linux.\n"
                    "Interface interativa desenvolvida com Python e Textual.\n"
                    "Núcleo funcional implementado em Bash.",
                    id="descricao",
                ),
                id="conteudo",
            ),
            id="container-principal",
        )

    def action_navegar(self, direcao: str) -> None:
        """Navega entre opções da interface."""
        self.app.notify(f"Navegação: {direcao}", severity="info", timeout=2)

    def action_selecionar(self) -> None:
        """Seleciona ou confirma a opção atual."""
        self.app.notify("Ação confirmada", severity="info", timeout=2)

    def action_voltar(self) -> None:
        """Volta ou cancela a ação atual."""
        self.app.notify("Ação cancelada", severity="warning", timeout=2)

    def action_sair(self) -> None:
        """Encerra a aplicação de forma controlada."""
        self.app.exit()

    def action_alternar_area(self) -> None:
        """Alterna entre áreas de interação."""
        self.app.notify("Área de interação alternada", severity="info", timeout=2)
