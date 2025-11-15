"""
Módulo de Formatação DOCX para Sistema Hórus V3.7

Orquestrador que delega formatação para módulos de seções.
Redução: 1921 linhas → ~180 linhas (-91%)

Modelo de referência: LAUDO MODELO - DEOCLECIO RODRIGUES PIRES.pdf
"""
from pathlib import Path
from random import Random

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Inches, Pt, RGBColor

from utils.docx import (
    add_cover_page,
    add_doctor_signature_page,
    add_footer_all_pages,
    add_header_for_remaining_pages,
)

from utils.docx.layouts import (
    DEFAULT_LAYOUT_KEY,
    LAYOUT_PROFILES,
    validate_layout_key,
)

from utils.docx.sections import (
    IdentificationSection,
    IntroducaoSection,
    MetodologiaSection,
    HistoricoSection,
    ExameSection,
    DiscussaoSection,
    QuestoesSection,
    ConclusaoSection,
    ReferenciasSection,
)


class LaudoDocxFormatter:
    """
    Formata laudos periciais em DOCX profissional.

    Arquitetura modular (V3.7):
    - Orquestrador leve (~180 linhas)
    - 9 módulos de seções independentes (~600 linhas total)
    - Redução total: -91% em relação ao código original
    """

    def __init__(
        self,
        *,
        default_layout: str = DEFAULT_LAYOUT_KEY,
        rng: Random | None = None,
    ) -> None:
        validate_layout_key(default_layout)
        self._default_layout = default_layout
        self._rng = rng
        self.active_layout = default_layout

        self.doc = Document()
        self._setup_styles()
        self._ensure_custom_styles()
        self._apply_layout_profile(default_layout)

    def _setup_styles(self):
        """Configura estilos globais do documento."""
        sections = self.doc.sections
        for section in sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.2)
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)

    def _ensure_custom_styles(self):
        """Cria estilos customizados necessários."""
        styles = self.doc.styles

        # Normal
        normal_style = styles['Normal']
        normal_style.font.name = 'Times New Roman'
        normal_style.font.size = Pt(12)
        normal_style.paragraph_format.line_spacing = 1.5

        # Heading 1
        heading1 = styles['Heading 1']
        heading1.font.name = 'Times New Roman'
        heading1.font.size = Pt(14)
        heading1.font.bold = True

        # BodyFirstPage (identificação)
        if 'BodyFirstPage' not in styles:
            body_first_page = styles.add_style('BodyFirstPage', WD_STYLE_TYPE.PARAGRAPH)
            body_first_page.base_style = normal_style

        # ReferenceItem (referências com hanging indent)
        if 'ReferenceItem' not in styles:
            reference_item = styles.add_style('ReferenceItem', WD_STYLE_TYPE.PARAGRAPH)
            reference_item.base_style = normal_style
            reference_item.paragraph_format.left_indent = Inches(0.5)
            reference_item.paragraph_format.first_line_indent = Inches(-0.5)

    def format_laudo(
        self,
        laudo_text: str,
        output_path: Path,
        context: dict | None = None,
        *,
        layout_variant: str | None = None,
        randomize_layout: bool = False,
        log_clean_operations: bool = False,
        show_section_headings: bool = True,
    ):
        """
        Formata laudo completo em DOCX profissional.

        MÉTODO PRINCIPAL - Orquestra todas as 9 seções.

        Args:
            laudo_text: Texto completo do laudo (TXT)
            output_path: Caminho para salvar DOCX
            layout_variant: Força um dos perfis presentes em LAYOUT_PROFILES
            randomize_layout: Escolhe um perfil aleatório (apenas layout/design)
            log_clean_operations: Registra em log quando cabeçalhos herdados são removidos
            show_section_headings: Exibe títulos das seções padronizados

        Estrutura:
        - Capa personalizada
        - Cabeçalho/rodapé
        - 9 seções: Identificação → Referências
        """
        # Reinicia documento para evitar resíduos entre execuções
        self.doc = Document()
        self._setup_styles()
        self._ensure_custom_styles()

        selected_layout = self._resolve_layout(layout_variant, randomize_layout)
        self._apply_layout_profile(selected_layout)

        # ========== CAPA + CABEÇALHO + RODAPÉ ==========
        add_cover_page(self.doc)
        add_header_for_remaining_pages(
            self.doc,
            enable_cleanup_logging=log_clean_operations,
        )
        add_footer_all_pages(self.doc)

        context = context or {}
        context_sections = context.get("sections", {})

        # ========== 1. IDENTIFICAÇÃO ==========
        identification_text = context_sections.get("identificacao")
        if identification_text:
            patient_info = IdentificationSection.extract_patient_info(identification_text)
        else:
            patient_info = IdentificationSection.extract_patient_info(laudo_text)
        IdentificationSection.format(
            self.doc,
            patient_info,
            include_heading=show_section_headings,
        )

        # ========== 2. INTRODUÇÃO ==========
        intro_text = context_sections.get("introducao") or IntroducaoSection.extract(laudo_text)
        if intro_text:
            IntroducaoSection.format(
                self.doc,
                intro_text,
                show_heading=show_section_headings,
            )

        # ========== 3. METODOLOGIA ==========
        metodo_text = context_sections.get("metodologia") or MetodologiaSection.extract(laudo_text)
        if metodo_text:
            MetodologiaSection.format(
                self.doc,
                metodo_text,
                show_heading=show_section_headings,
            )

        # ========== 4. HISTÓRICO (NARRATIVO!) ==========
        historico_text = context_sections.get("historico") or HistoricoSection.extract(laudo_text)
        if historico_text:
            HistoricoSection.format(
                self.doc,
                historico_text,
                show_heading=show_section_headings,
            )

        # ========== 5. EXAME DO PERICIANDO ==========
        exame_text = context_sections.get("exame_fisico") or ExameSection.extract(laudo_text)
        if exame_text:
            ExameSection.format(
                self.doc,
                exame_text,
                show_heading=show_section_headings,
            )

        # ========== 6. DISCUSSÃO TÉCNICA ==========
        discussao_text = context_sections.get("discussao") or DiscussaoSection.extract(laudo_text)
        if discussao_text:
            DiscussaoSection.format(
                self.doc,
                discussao_text,
                show_heading=show_section_headings,
            )

        # ========== 7. QUESTÕES PERTINENTES ==========
        questoes_text = context_sections.get("quesitos") or QuestoesSection.extract(laudo_text)
        if questoes_text:
            QuestoesSection.format(
                self.doc,
                questoes_text,
                show_heading=show_section_headings,
            )

        # ========== 8. CONCLUSÃO ==========
        conclusao_text = context_sections.get("conclusao") or ConclusaoSection.extract(laudo_text)
        if conclusao_text:
            ConclusaoSection.format(
                self.doc,
                conclusao_text,
                show_heading=show_section_headings,
            )

        # ========== 9. REFERÊNCIAS BIBLIOGRÁFICAS ==========
        refs_text = context_sections.get("referencias") or ReferenciasSection.extract(laudo_text)
        if refs_text:
            ReferenciasSection.format(
                self.doc,
                refs_text,
                show_heading=show_section_headings,
            )

        # ========== PÁGINA DE ASSINATURA DO MÉDICO ==========
        # CORREÇÃO FASE 1.2: Adiciona assinatura na última página (modelo Ártemis)
        add_doctor_signature_page(self.doc)

        # ========== FINALIZAÇÃO ==========
        self._apply_font_globally()
        self.doc.save(output_path)

    def _resolve_layout(self, layout_variant: str | None, randomize_layout: bool) -> str:
        if layout_variant is not None:
            validate_layout_key(layout_variant)
            return layout_variant

        if randomize_layout:
            rng = self._rng or Random()
            return rng.choice(list(LAYOUT_PROFILES.keys()))

        return self._default_layout

    def _apply_layout_profile(self, layout_key: str) -> None:
        validate_layout_key(layout_key)
        profile = LAYOUT_PROFILES[layout_key]

        styles = self.doc.styles
        normal_style = styles['Normal']
        normal_style.font.name = profile.body_font
        normal_style.font.size = Pt(profile.body_font_size)
        normal_style.paragraph_format.line_spacing = profile.line_spacing

        heading1 = styles['Heading 1']
        heading1.font.name = profile.body_font
        heading1.font.size = Pt(14)
        heading1.font.bold = True
        heading1.font.color.rgb = RGBColor(*profile.heading_color_rgb)

        margins = profile.margins_inches
        if margins:
            top, bottom, left, right = margins
            for section in self.doc.sections:
                section.top_margin = Inches(top)
                section.bottom_margin = Inches(bottom)
                section.left_margin = Inches(left)
                section.right_margin = Inches(right)
        else:
            for section in self.doc.sections:
                section.top_margin = Inches(1.0)
                section.bottom_margin = Inches(1.2)
                section.left_margin = Inches(1.0)
                section.right_margin = Inches(1.0)

        self.active_layout = layout_key

    def _apply_font_globally(self):
        """
        Aplica Times New Roman 12pt em todo documento (fallback).

        Garante consistência mesmo se algum módulo esquecer de aplicar fonte.
        """
        for paragraph in self.doc.paragraphs:
            if paragraph.paragraph_format.line_spacing is None:
                paragraph.paragraph_format.line_spacing = 1.5

            for run in paragraph.runs:
                try:
                    run.font.name = 'Times New Roman'
                except:
                    run.font.name = 'Times'  # Fallback

                if run.font.size is None or run.font.size == Pt(0):
                    run.font.size = Pt(12)


# ========== COMPATIBILIDADE RETROATIVA ==========
# Método antigo para não quebrar código existente
def format_laudo_narrativo(laudo_text: str, output_path: Path):
    """
    DEPRECATED: Usar LaudoDocxFormatter().format_laudo() ao invés.

    Mantido para compatibilidade com código existente.
    """
    formatter = LaudoDocxFormatter()
    formatter.format_laudo(laudo_text, output_path)
