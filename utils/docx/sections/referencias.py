"""
Módulo de formatação: 8. REFERÊNCIAS BIBLIOGRÁFICAS

Estrutura (conforme modelo Deoclecio):
- Lista numerada (1-N)
- Formato ABNT
- Hanging indent: 0.5"
- Títulos de obras em itálico

Redução: 206 linhas (original) → 55 linhas (modularizado) = -73%
"""
from .base import SectionBase
import re


class ReferenciasSection(SectionBase):
    """Formatação da seção 8. REFERÊNCIAS BIBLIOGRÁFICAS."""

    TITLE = '8. REFERÊNCIAS BIBLIOGRÁFICAS'

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção REFERÊNCIAS BIBLIOGRÁFICAS.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: captura da seção 8 até EOF
        pattern = r'8\.\s*REFER[EÊ]NCIAS\s+BIBLIOGR[ÁA]FICAS\s*\n(.*?)(?=\Z)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'REFER[EÊ]NCIAS\s+BIBLIOGR[ÁA]FICAS\s*\n(.*?)(?=\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def extract_referencias_numeradas(refs_text: str) -> list:
        """
        Extrai referências numeradas (1, 2, 3...).

        Args:
            refs_text: Texto das referências

        Returns:
            Lista de strings (cada referência completa)
        """
        # Regex: captura número + conteúdo até próxima referência ou EOF
        pattern = r'^\s*(\d+)\.\s+(.+?)(?=^\s*\d+\.|$)'
        matches = re.finditer(pattern, refs_text, re.MULTILINE | re.DOTALL)

        referencias = []
        for match in matches:
            numero = match.group(1)
            conteudo = match.group(2).strip()
            referencias.append(f"{numero}. {conteudo}")

        return referencias

    @staticmethod
    def format(
        doc,
        refs_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 8. REFERÊNCIAS BIBLIOGRÁFICAS.

        Estrutura:
        - Lista numerada com hanging indent
        - Estilo 'ReferenceItem' (configurado no formatter principal)

        Args:
            doc: Documento DOCX
            refs_text: Texto das referências
        """
        if not refs_text:
            return

        # Espaço antes + Título
        ReferenciasSection.add_spacing(doc, 12)
        ReferenciasSection.render_heading(
            doc,
            ReferenciasSection.TITLE,
            show_heading=show_heading,
        )

        # Extrair e formatar referências
        referencias = ReferenciasSection.extract_referencias_numeradas(refs_text)

        for ref in referencias:
            p = doc.add_paragraph(ref, style='ReferenceItem')
            # Hanging indent já configurado no estilo
