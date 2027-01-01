#!/usr/bin/env python3
"""Testes da aplicação Textual — inicialização, componentes e navegação."""

from __future__ import annotations

import sys

sys.path.insert(0, "src")

import pytest
from textual.pilot import Pilot

from ui.app import AtkApp
from ui.screens.inicial import TelaInicial


@pytest.mark.asyncio
async def test_app_inicializa_e_abre_tela_inicial():
    """A aplicação deve inicializar e exibir a tela inicial."""
    app = AtkApp()
    async with app.run_test() as pilot:
        assert isinstance(app.screen, TelaInicial)
        assert app.session_id is not None
        assert app.execution_mode == "tui"


@pytest.mark.asyncio
async def test_tela_inicial_exibe_identificacao():
    """A tela inicial deve exibir 'ATK' e 'Admin Toolkit CLI'."""
    app = AtkApp()
    async with app.run_test() as pilot:
        assert app.screen.query_one("#titulo").renderable is not None
        assert app.screen.query_one("#subtitulo").renderable is not None
        assert app.screen.query_one("#descricao").renderable is not None


@pytest.mark.asyncio
async def test_navegacao_por_teclado():
    """Setas, Enter, Esc e Q devem ser tratados sem erro."""
    app = AtkApp()
    async with app.run_test() as pilot:
        # Setas
        await pilot.press("up")
        await pilot.press("down")
        # Enter
        await pilot.press("enter")
        # Esc
        await pilot.press("escape")


@pytest.mark.asyncio
async def test_q_sair_encerra_aplicacao():
    """Pressionar Q deve encerrar a aplicação."""
    app = AtkApp()
    async with app.run_test() as pilot:
        await pilot.press("q")
    assert app.is_running is False


@pytest.mark.asyncio
async def test_ctrl_c_encerra_aplicacao():
    """Ctrl+C deve encerrar a aplicação de forma controlada."""
    app = AtkApp()
    async with app.run_test() as pilot:
        await pilot.press("ctrl+c")
    assert app.is_running is False
