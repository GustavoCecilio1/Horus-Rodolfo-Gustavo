"""
Módulo de Conclusão Pericial - Sistema Hórus V3.8+

REFATORAÇÃO: 04/11/2025 00:15
Objetivo: Modularização do ConclusionAgent (1066 → ~350 linhas)

Arquitetura:
- incapacity_calculator.py: Cálculo conservador de grau de incapacidade
- sequelae_transformer.py: Transformação de sequelas (treatment → functional)
- conclusion_generator.py: Orquestrador principal (class ConclusionAgent)

Benefícios:
- Separação de responsabilidades
- Testes unitários mais fáceis
- Manutenção simplificada
- Reutilização de lógica

Exemplo de uso:
    from agents.conclusion import ConclusionAgent

    agent = ConclusionAgent()
    result = agent.process(medical_data)
"""

from .conclusion_generator import ConclusionAgent

__all__ = ['ConclusionAgent']
__version__ = '3.8.1'
__refactored__ = '2025-11-04 00:15'
