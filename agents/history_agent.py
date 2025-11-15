"""
Compatibilidade retroativa para HistoryAgent.

Os testes legados importam `agents.history_agent.HistoryAgent`. Desde a
refatoração V3.5 o nome da classe mudou para `HistoryAgentV35`, localizada em
`history_agent_v3_5.py`. Este módulo provê um alias estável para manter os
testes existentes funcionando.
"""

from .history_agent_v3_5 import HistoryAgentV35

HistoryAgent = HistoryAgentV35

__all__ = ["HistoryAgent"]

