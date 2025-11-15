"""Funções auxiliares para formatação das seções do laudo DOCX."""

import re
from typing import List, Dict

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


def _parse_quesitos_raw(quesitos_text: str) -> List[Dict[str, str]]:
    """Extrai quesitos no formato legacy "QUESITO N" → pergunta/resposta."""

    text = quesitos_text.strip()
    if text.lower().startswith('6.'):
        text = '\n'.join(text.splitlines()[1:])

    # CORREÇÃO FASE 1.3: Aceitar formato markdown "**Q1. Pergunta?**"
    # Padrão 1: Formato markdown do agent atual
    markdown_pattern = re.compile(
        r"\*\*Q(\d+)\.\s*(.+?)\?\*\*\s*(?:R[:\-]?\s*)?(.+?)(?=\n\s*\*\*Q\d+\.|\Z)",
        re.DOTALL | re.IGNORECASE
    )

    markdown_matches = markdown_pattern.findall(text)
    if markdown_matches:
        parsed = []
        for numero, pergunta, resposta in markdown_matches:
            parsed.append({
                'numero': numero.strip(),
                'pergunta': ' '.join(pergunta.split()).strip(),
                'resposta': ' '.join(resposta.split()).strip(),
            })
        return parsed

    # Padrão 2: Formato legacy "QUESITO N:"
    pattern = re.compile(
        r"QUESITO\s+(\d+)[:\-]?\s*(.+?)\?\s*R[:\-]?\s*(.+?)(?=\n\s*QUESITO\s+\d+[:\-]?|\Z)",
        re.DOTALL | re.IGNORECASE,
    )

    matches = pattern.findall(text)
    parsed = []
    for numero, pergunta, resposta in matches:
        pergunta_limpa = ' '.join(pergunta.split())
        resposta_limpa = ' '.join(resposta.split())
        parsed.append(
            {
                'numero': numero.strip(),
                'pergunta': pergunta_limpa.strip(),
                'resposta': resposta_limpa.strip(),
            }
        )

    if parsed:
        return parsed

    fallback_pattern = re.compile(
        r'(\d+)\.\s*(.+?)\?\s*(.+?)(?=\n\s*\d+\.\s|\Z)',
        re.DOTALL,
    )

    for numero, pergunta, resposta in fallback_pattern.findall(text):
        parsed.append(
            {
                'numero': numero.strip(),
                'pergunta': ' '.join(pergunta.split()).strip(),
                'resposta': ' '.join(resposta.split()).strip(),
            }
        )

    return parsed


def format_quesitos_section(document: Document, quesitos_text: str) -> None:
    """Formata a seção de quesitos em estilo "Questões Pertinentes"."""

    quesitos = _parse_quesitos_raw(quesitos_text)

    # heading = document.add_heading('6. QUESTÕES PERTINENTES', level=1)  # REMOVIDO: título duplicado (correção 03/11/2025)
    # if heading.runs:
    #     heading.runs[0].font.size = Pt(14)
    #     heading.runs[0].font.bold = True
    #     heading.runs[0].font.name = 'Times New Roman'

    for item in quesitos:
        numero = item['numero']
        pergunta = item['pergunta']
        resposta = item['resposta']

        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.line_spacing = 1.5
        paragraph.paragraph_format.space_after = Pt(12)

        question_run = paragraph.add_run(f"{numero}. {pergunta}? ")
        question_run.font.bold = True
        question_run.font.size = Pt(12)
        question_run.font.name = 'Times New Roman'

        answer_run = paragraph.add_run(resposta)
        answer_run.font.bold = False
        answer_run.font.size = Pt(12)
        answer_run.font.name = 'Times New Roman'


def _normalize_exame_items(exame_text: str) -> List[str]:
    """Retorna lista de itens formatados com bullet simples."""

    lines = exame_text.splitlines()
    items: List[str] = []
    current = ''

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith('4.'):
            # Ignorar título legado
            continue

        if stripped.startswith('●'):
            if current:
                items.append(current.strip())
            current = stripped
        elif stripped.startswith(('◦', '-', '*')):
            text = stripped.lstrip('◦-*').strip()
            if current:
                current = f"{current} {text}"
            else:
                current = f"● {text}"
        else:
            if current:
                current = f"{current} {stripped}"
            else:
                current = f"● {stripped}"

    if current:
        items.append(current.strip())

    normalized = []
    for item in items:
        if not item.startswith('●'):
            item = f"● {item.lstrip('●').strip()}"
        normalized.append(item)

    return normalized


def format_physical_exam_section(document: Document, exame_text: str) -> None:
    """Formata exame físico utilizando bullets simples (●)."""

    items = _normalize_exame_items(exame_text)

    for item in items:
        paragraph = document.add_paragraph(item)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.line_spacing = 1.5
        paragraph.paragraph_format.space_after = Pt(8)

        for run in paragraph.runs:
            run.font.size = Pt(12)
            run.font.name = 'Times New Roman'


def apply_section_heading_style(paragraph) -> None:
    """Aplica estilo padrão para títulos de seção.

    Implementação completa será fornecida na Fase 3.
    """

    raise NotImplementedError("Implementar estilo de títulos na Fase 3")

