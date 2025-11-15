"""
Módulo de formatação: 4. EXAME DO PERICIANDO

Estrutura (conforme modelo Deoclecio):
● Estado Geral: descrição
● Limitações Gerais: descrição
● Coluna Lombar: descrição
● Membro Superior Esquerdo: descrição

4.2. Exames Complementares (Achados de Imagem)
● Ressonância Magnética...
● Ultrassonografia...

Redução: 273 linhas (original complexo) → 60 linhas (simplificado) = -80%
IMPORTANTE: NÃO criar lógica complexa de hierarquia! Bullets simples.
"""
from docx.shared import Pt, Inches
from .base import SectionBase
import re


class ExameSection(SectionBase):
    """Formatação da seção 4. EXAME DO PERICIANDO (simplificado)."""

    TITLE = '4. EXAME DO PERICIANDO'

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção EXAME DO PERICIANDO.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: aceita "EXAME DO PERICIANDO" ou "EXAME ATUAL"
        pattern = r'\s*4\.\s*EXAME\s+(?:DO\s+PERICIANDO|ATUAL)\s*\n(.*?)(?=\n\s*5\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'\s*EXAME\s+(?:DO\s+PERICIANDO|ATUAL)\s*\n(.*?)(?=\n\s*5\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        exame_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 4. EXAME DO PERICIANDO.

        SIMPLIFICADO: Preserva bullets originais do TXT.
        NÃO tenta detectar hierarquia complexa!

        Args:
            doc: Documento DOCX
            exame_text: Texto do exame
        """
        # Espaço antes + Título
        ExameSection.add_spacing(doc, 12)
        ExameSection.render_heading(
            doc,
            ExameSection.TITLE,
            show_heading=show_heading,
        )

        # Processar linha por linha (SIMPLES!)
        if exame_text:
            linhas = exame_text.split('\n')

            for linha in linhas:
                linha_strip = linha.strip()

                if not linha_strip:
                    continue

                # Detectar subseção (ex: "4.2. Exames Complementares")
                if re.match(r'^4\.\d+', linha_strip):
                    # Subseção em negrito
                    p = doc.add_paragraph()
                    run = p.add_run(linha_strip)
                    run.font.bold = True
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)
                    p.paragraph_format.space_after = Pt(6)

                # Detectar bullet principal (● )
                elif linha_strip.startswith('●'):
                    texto = linha_strip[1:].strip()

                    # Separar label (antes do ':') do conteúdo
                    if ':' in texto:
                        label, conteudo = texto.split(':', 1)

                        p = doc.add_paragraph()
                        p.add_run('● ')
                        run_label = p.add_run(label + ':')
                        run_label.font.bold = True
                        run_label.font.name = 'Times New Roman'
                        run_label.font.size = Pt(12)

                        if conteudo.strip():
                            run_content = p.add_run(' ' + conteudo.strip())
                            run_content.font.name = 'Times New Roman'
                            run_content.font.size = Pt(12)

                        p.paragraph_format.left_indent = Inches(0.5)
                        p.paragraph_format.space_after = Pt(6)
                    else:
                        # Bullet sem label
                        p = doc.add_paragraph(linha_strip)
                        p.paragraph_format.left_indent = Inches(0.5)

                # Detectar sub-bullet (○ )
                elif linha_strip.startswith('○'):
                    p = doc.add_paragraph(linha_strip)
                    p.paragraph_format.left_indent = Inches(1.0)
                    p.paragraph_format.space_after = Pt(3)

                # Texto normal (indentado)
                else:
                    p = doc.add_paragraph(linha_strip)
                    p.paragraph_format.left_indent = Inches(0.5)
