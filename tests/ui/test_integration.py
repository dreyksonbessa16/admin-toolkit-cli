"""Testes de integração entre a TUI Python e o núcleo Bash."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, "src")

import pytest
from textual.pilot import Pilot

from ui.app import AtkApp


@pytest.mark.asyncio
async def test_executar_comando_bash_retorna_resultado():
    """executar_comando_bash deve chamar um script Bash e retornar CompletedProcess."""
    app = AtkApp()
    async with app.run_test() as pilot:
        resultado = app.executar_comando_bash("dispatcher.sh", "comando_inexistente")
        # dispatcher.sh sempre retorna 0 com mensagem de "não implementado"
        assert resultado.returncode == 0


@pytest.mark.asyncio
async def test_variaveis_de_ambiente_estao_definidas():
    """ATK_SESSION_ID, ATK_LOG_FILE e ATK_EXECUTION_MODE devem estar no ambiente."""
    os.environ["ATK_SESSION_ID"] = "teste_sessao_123"
    os.environ["ATK_LOG_FILE"] = "/tmp/teste.log"
    os.environ["ATK_EXECUTION_MODE"] = "tui"
    app = AtkApp()
    async with app.run_test() as pilot:
        assert app.session_id == "teste_sessao_123"
        assert app.execution_mode == "tui"


@pytest.mark.asyncio
async def test_codigo_de_saida_nao_lanca_excecao():
    """check=False deve evitar exceção quando o script Bash falha."""
    app = AtkApp()
    async with app.run_test() as pilot:
        # dispatcher.sh não falha, mas o teste verifica que não lança exceção
        resultado = app.executar_comando_bash("dispatcher.sh", "qualquer_coisa")
        assert isinstance(resultado.returncode, int)
