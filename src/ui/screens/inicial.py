"""Tela inicial do ATK.

Exibe a identificação da aplicação e uma apresentação simples da interface.
Não antecipa categorias, ferramentas ou funcionalidades ainda não definidas.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container, Center, Vertical
from textual.screen import Screen
from textual.widgets import Static, Label


class TelaInicial(Screen):
    """Primeira tela da TUI. Exibe identificação da aplicação."""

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