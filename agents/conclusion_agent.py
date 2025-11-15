"""
ConclusionAgent - Compatibilidade Retroativa (V3.8.1 Refatorado)

REFATORAÇÃO: 04/11/2025 01:00
Mudanças:
- Arquivo original movido para: conclusion_agent_LEGACY_backup_20251104.py
- Nova implementação modular em: agents/conclusion/
- Este arquivo mantém compatibilidade com imports existentes

Arquitetura Refatorada:
agents/conclusion/
├── __init__.py (exporta ConclusionAgent)
├── incapacity_calculator.py (~200 linhas)
├── sequelae_transformer.py (~180 linhas)
└── conclusion_generator.py (~350 linhas)

Total: ~730 linhas modulares vs. 1066 linhas monolíticas (-32%)

Benefícios:
✅ Separação de responsabilidades
✅ Testes unitários mais fáceis
✅ Manutenção simplificada
✅ Reutilização de componentes

Uso (permanece idêntico):
    from agents.conclusion_agent import ConclusionAgent

    agent = ConclusionAgent()
    result = agent.process(medical_data)
"""

# Importar do módulo refatorado para manter compatibilidade
from agents.conclusion import ConclusionAgent

__all__ = ['ConclusionAgent']
__version__ = '3.8.1'
__refactored__ = '2025-11-04 01:00'
__legacy_backup__ = 'conclusion_agent_LEGACY_backup_20251104.py'
