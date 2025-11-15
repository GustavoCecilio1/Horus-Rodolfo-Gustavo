"""
Módulo de formatação: 3. HISTÓRICO

Estrutura (conforme modelo Deoclecio):
- NARRATIVO PURO (SEM TABELA!)
- 3-4 parágrafos corridos
- Datas integradas naturalmente ao texto
- Estabelece NEXO CAUSAL

Redução: ~60 linhas (original com tabela) → 30 linhas (narrativo) = -50%
"""
from .base import SectionBase
import re


class HistoricoSection(SectionBase):
    """Formatação da seção 3. HISTÓRICO (narrativo - SEM tabela)."""

    TITLE = '3. HISTÓRICO'

    @staticmethod
    def _strip_internal_title(text: str) -> str:
        if not text:
            return ""

        lines = text.splitlines()

        while lines and not lines[0].strip():
            lines.pop(0)

        if lines and re.match(r'^\s*\d+\.\s*HISTÓRICO\s*$', lines[0], re.IGNORECASE):
            lines.pop(0)
        elif lines and re.match(r'^\s*HISTÓRICO\s*$', lines[0], re.IGNORECASE):
            lines.pop(0)

        return "\n".join(lines).strip('\n')

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção HISTÓRICO.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: captura da seção 3 até seção 4
        pattern = r'\s*3\.\s*HISTÓRICO\s*\n(.*?)(?=\n\s*4\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'\s*HISTÓRICO\s*\n(.*?)(?=\n\s*4\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        historico_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 3. HISTÓRICO como NARRATIVA (SEM tabela!).

        Exemplo (Modelo Deoclecio):
        - Parágrafo 1: Profissão + atividade
        - Parágrafo 2: Nexo causal (vínculo + DID)
        - Parágrafo 3: Evolução clínica
        - Parágrafo 4: Estado atual

        Args:
            doc: Documento DOCX
            historico_text: Texto do histórico
        """
        # Espaço antes + Título
        HistoricoSection.add_spacing(doc, 12)
        HistoricoSection.render_heading(
            doc,
            HistoricoSection.TITLE,
            show_heading=show_heading,
        )

        # Parágrafos narrativos (NÃO gera tabela!)
        if historico_text:
            historico_text = HistoricoSection._strip_internal_title(historico_text)
            paragrafos = [p.strip() for p in historico_text.split('\n\n') if p.strip()]
            for paragrafo in paragrafos:
                paragrafo_formatado = HistoricoSection.add_justified_paragraph(doc, paragrafo)

                if re.match(r'^a\s+documenta[cç][aã]o\s+m[eé]dica', paragrafo, re.IGNORECASE):
                    for run in paragrafo_formatado.runs:
                        if run.text.strip():
                            run.font.italic = True
