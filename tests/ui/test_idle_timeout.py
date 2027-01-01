"""Testes de timeout de inatividade da TUI.

Valida apenas comportamento externo, não detalhes de implementação
(conforme a Spec, seção "Decisões de Teste").
"""

from __future__ import annotations

import sys

sys.path.insert(0, "src")

import pytest
from textual.pilot import Pilot

from ui.app import AtkApp, TEMPO_LIMITE_INATIVIDADE, TEMPO_AVISO_INATIVIDADE


def test_tempo_limite_inatividade_eh_15_minutos():
    """O tempo padrão de inatividade deve ser 15 minutos (900 segundos)."""
    assert TEMPO_LIMITE_INATIVIDADE == 15 * 60


def test_tempo_aviso_inatividade_eh_1_minuto():
    """O aviso deve ser exibido 1 minuto antes do encerramento (60 segundos)."""
    assert TEMPO_AVISO_INATIVIDADE == 60


@pytest.mark.asyncio
async def test_interacoes_teclado_nao_encerram_aplicacao_prematuramente():
    """Pressionar teclas mantém a aplicação rodando (contador de inatividade reinicia)."""
    app = AtkApp()
    async with app.run_test() as pilot:
        # Várias interações reais de teclado
        await pilot.press("up")
        await pilot.press("down")
        await pilot.press("enter")
        await pilot.press("tab")
        # A aplicação continua rodando (não encerrou por inatividade)
        assert app.is_running


@pytest.mark.asyncio
async def test_q_sair_encerra_aplicacao():
    """Pressionar Q encerra a aplicação de forma controlada (comportamento público do timeout/encerramento)."""
    app = AtkApp()
    async with app.run_test() as pilot:
        await pilot.press("q")
    assert app.is_running is False
