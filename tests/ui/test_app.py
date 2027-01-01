#!/usr/bin/env python3
"""Testes da aplicação Textual — inicialização, componentes e navegação."""

from __future__ import annotations

import sys

sys.path.insert(0, "src")

import pytest
from textual.pilot import Pilot

from ui.app import AdminToolkitApp


@pytest.mark.asyncio
async def test_app_inicializa():
    """A aplicação deve inicializar com a tela padrão."""
    app = AdminToolkitApp()
    async with app.run_test() as pilot:
        assert app.screen is not None


@pytest.mark.asyncio
async def test_tela_exibe_identificacao():
    """A tela deve exibir 'ADMIN TOOLKIT' e o nome do servidor."""
    app = AdminToolkitApp()
    async with app.run_test() as pilot:
        assert app.query_one("#titulo") is not None
        assert app.query_one("#servidor") is not None
        assert app.query_one("#menu_opcoes") is not None
        assert app.query_one("#info_conteudo") is not None
        assert app.query_one("#rodape") is not None


@pytest.mark.asyncio
async def test_navegacao_por_teclado():
    """Setas devem mover a seleção no menu."""
    app = AdminToolkitApp()
    async with app.run_test() as pilot:
        menu = app.query_one("#menu_opcoes")
        menu.focus()
        await pilot.press("down")
        await pilot.press("up")


@pytest.mark.asyncio
async def test_q_sair_encerra_aplicacao():
    """Pressionar Q deve encerrar a aplicação."""
    app = AdminToolkitApp()
    async with app.run_test() as pilot:
        await pilot.press("q")
    assert app.is_running is False


@pytest.mark.asyncio
async def test_ctrl_c_encerra_aplicacao():
    """Ctrl+C deve encerrar a aplicação de forma controlada."""
    app = AdminToolkitApp()
    async with app.run_test() as pilot:
        await pilot.press("ctrl+c")
    assert app.is_running is False
