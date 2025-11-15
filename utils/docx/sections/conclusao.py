"""
Módulo de formatação: 7. CONCLUSÃO

Estrutura (conforme modelo Deoclecio):
- 3 parágrafos assertivos obrigatórios
- P1 (25-45 palavras): "Após análise detalhada..."
- P2 (35-55 palavras): "As sequelas são..."
- P3 (35-65 palavras): "O quadro clínico... Lei 8.213/91 + Decreto 3.048/99"

Redução: 141 linhas (original) → 40 linhas (modularizado) = -72%
"""
from docx.shared import Pt
from .base import SectionBase
import re


class ConclusaoSection(SectionBase):
    """Formatação da seção 7. CONCLUSÃO (3 parágrafos)."""

    TITLE = '7. CONCLUSÃO'

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção CONCLUSÃO.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: captura da seção 7 até seção 8 ou EOF
        pattern = r'7\.\s*CONCLUS[ÃA]O\s*\n(.*?)(?=\n\s*(?:8\.|REFER)|\Z)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'CONCLUS[ÃA]O\s*\n(.*?)(?=\n\s*(?:REFER|ASSIN)|\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        conclusao_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 7. CONCLUSÃO (3 parágrafos + Pontos Principais).

        Estrutura (conforme modelo Ártemis - José Pereira Rodrigues):
        - Título: "7. CONCLUSÃO" (14pt negrito centralizado)
        - 3 parágrafos justificados, espaçamento 12pt
        - [OPCIONAL] Pontos Principais da Conclusão (bullets ●)

        Args:
            doc: Documento DOCX
            conclusao_text: Texto da conclusão
        """
        # Espaço antes + Título
        ConclusaoSection.add_spacing(doc, 12)
        ConclusaoSection.render_heading(
            doc,
            ConclusaoSection.TITLE,
            show_heading=show_heading,
        )

        # CORREÇÃO FASE 2.3: Separar parágrafos principais de "Pontos Principais"
        main_text = conclusao_text
        pontos_text = None

        if "Pontos Principais" in conclusao_text or "Pontos principais" in conclusao_text:
            # Dividir texto em duas partes
            pontos_pattern = r'(Pontos [Pp]rincipais.*)'
            match = re.search(pontos_pattern, conclusao_text, re.DOTALL)
            if match:
                pontos_text = match.group(1)
                main_text = conclusao_text[:match.start()].strip()

        # Extrair primeiros 3 parágrafos principais
        if main_text:
            paragrafos = [p.strip() for p in main_text.split('\n\n') if p.strip()][:3]

            for paragrafo in paragrafos:
                if paragrafo:
                    p = ConclusaoSection.add_justified_paragraph(doc, paragrafo)
                    p.paragraph_format.space_after = Pt(12)

        # Adicionar seção "Pontos Principais" (se existir)
        if pontos_text:
            ConclusaoSection.add_spacing(doc, 12)

            # Título da sub-seção
            p_title = doc.add_paragraph()
            run = p_title.add_run('Pontos Principais da Conclusão:')
            run.font.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            p_title.paragraph_format.space_after = Pt(6)

            # Extrair bullets (●)
            linhas = pontos_text.split('\n')
            for linha in linhas:
                linha_strip = linha.strip()
                if linha_strip.startswith('●'):
                    p = doc.add_paragraph(linha_strip)
                    p.paragraph_format.left_indent = Pt(36)  # 0.5 inch
                    p.paragraph_format.space_after = Pt(6)

                    for run in p.runs:
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(12)
