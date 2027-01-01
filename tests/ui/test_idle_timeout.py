#!/usr/bin/env python3
"""Testes de configuração da TUI."""

from __future__ import annotations

import sys

sys.path.insert(0, "src")

import pytest

from ui.app import AdminToolkitApp, TEMPO_LIMITE_INATIVIDADE, TEMPO_AVISO_INATIVIDADE


def test_tempo_limite_inatividade_eh_15_minutos():
    """O tempo padrão de inatividade deve ser 15 minutos (900 segundos)."""
    assert TEMPO_LIMITE_INATIVIDADE == 15 * 60


def test_tempo_aviso_inatividade_eh_1_minuto():
    """O aviso deve ser exibido 1 minuto antes do encerramento (60 segundos)."""
    assert TEMPO_AVISO_INATIVIDADE == 60


@pytest.mark.asyncio
async def test_app_inicializa():
    """A aplicação deve inicializar."""
    app = AdminToolkitApp()
    async with app.run_test() as pilot:
        assert app.screen is not None
