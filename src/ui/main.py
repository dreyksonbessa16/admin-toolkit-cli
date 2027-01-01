"""Inicialização da interface TUI.

Cria a aplicação Textual e inicia o loop de eventos.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Garante que o diretório src/ esteja no caminho de busca para encontrar o pacote ui
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ui.app import main


if __name__ == "__main__":
    main()
