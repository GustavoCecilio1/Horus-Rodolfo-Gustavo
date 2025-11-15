"""
Módulos de formatação de seções do laudo.

Cada módulo é responsável por:
- Extrair conteúdo de uma seção do TXT
- Formatar seção no DOCX

Estrutura modular (V3.7):
- base.py: Utilitários comuns (3 métodos)
- identification.py: FASE 1 - Identificação
- introducao.py: FASE 2 - Introdução
- metodologia.py: FASE 3 - Metodologia
- historico.py: FASE 4 - Histórico (NARRATIVO!)
- exame.py: FASE 5 - Exame (SIMPLIFICADO!)
- discussao.py: FASE 6 - Discussão
- questoes.py: FASE 7 - Questões
- conclusao.py: FASE 8 - Conclusão
- referencias.py: FASE 9 - Referências ABNT

Redução total: ~1200 linhas (original) → ~600 linhas (modularizado) = -50%
"""
from .base import SectionBase
from .identification import IdentificationSection
from .introducao import IntroducaoSection
from .metodologia import MetodologiaSection
from .historico import HistoricoSection
from .exame import ExameSection
from .discussao import DiscussaoSection
from .questoes import QuestoesSection
from .conclusao import ConclusaoSection
from .referencias import ReferenciasSection


def apply_section_heading_style(doc, title: str, level: int = 1):
    """Compatibilidade: aplica estilo padrão de heading para seções."""

    return SectionBase.add_heading(doc, title, level=level)


def format_physical_exam_section(doc, exame_text: str):
    """Compatibilidade: formata seção 4 usando implementação legada."""

    from utils.docx.sections_legacy import format_physical_exam_section as legacy_format

    return legacy_format(doc, exame_text)


def format_quesitos_section(doc, questoes_text: str):
    """Compatibilidade: formata seção 6 usando QuestoesSection."""

    return QuestoesSection.format(doc, questoes_text)

__all__ = [
    'SectionBase',
    'IdentificationSection',
    'IntroducaoSection',
    'MetodologiaSection',
    'HistoricoSection',
    'ExameSection',
    'DiscussaoSection',
    'QuestoesSection',
    'ConclusaoSection',
    'ReferenciasSection',
    'apply_section_heading_style',
    'format_physical_exam_section',
    'format_quesitos_section',
]
