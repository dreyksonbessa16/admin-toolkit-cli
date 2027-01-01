# ADR-0004 — Timeout de inatividade da sessão TUI

## Status

Aceito

## Contexto

A sessão TUI deve ser encerrada automaticamente após um período de inatividade, com aviso prévio.

## Decisão

- Tempo padrão: 15 minutos de inatividade.
- Aviso: 1 minuto antes do encerramento.
- O contador reinicia apenas com interações reais do usuário (navegação, seleção, ações).
- Atualizações automáticas de tela, animações e mensagens de status não reiniciam o contador.
- Encerramento controlado: registra motivo e duração da sessão no log.
- A configuração deve permitir alteração ou desativação futura.

## Consequências

- Positivo: sessões não ficam abertas indefinidamente; usuário é avisado antes do encerramento.
- Negativo: requer mecanismo de detecção de idle na TUI que distinga interação real de atualizações automáticas.
