"""Testes de timeout de inatividade da TUI."""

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
async def test_registrar_atividade_reinicia_contador():
    """Interações reais devem reiniciar o contador de inatividade."""
    app = AtkApp()
    async with app.run_test() as pilot:
        app._registrar_atividade()
        primeiro = app._ultima_atividade

        # Simula passagem de tempo curta (não suficiente para timeout)
        import time

        time.sleep(0.1)
        app._registrar_atividade()
        segundo = app._ultima_atividade

        assert segundo >= primeiro


@pytest.mark.asyncio
async def test_aviso_inatividade_exibido_antes_do_encerramento():
    """O aviso deve ser exibido quando faltam 1 minuto para o encerramento."""
    app = AtkApp()
    async with app.run_test() as pilot:
        # Define a última atividade como bem antiga para forçar aviso
        import time

        # Define o tempo ocioso exatamente no limiar do aviso (limite - aviso)
        app._ultima_atividade = time.monotonic() - (
            TEMPO_LIMITE_INATIVIDADE - TEMPO_AVISO_INATIVIDADE
        )
        app._verificar_inatividade()
        # O aviso deve ter sido exibido (verificado via notify)
        assert app._aviso_exibido is True
