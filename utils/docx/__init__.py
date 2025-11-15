"""Pacote utilitário para componentes de formatação DOCX do HÓRUS."""

from pathlib import Path

from .cover import add_cover_page, add_doctor_signature_page  # noqa: F401
from .headers_footers import (  # noqa: F401
    add_footer_all_pages,
    add_header_for_remaining_pages,
)
# Imports do arquivo sections_legacy.py (antigo - manter compatibilidade)
from .sections_legacy import (  # noqa: F401
    format_physical_exam_section,
    apply_section_heading_style,
    format_quesitos_section,
)
from .references import (  # noqa: F401
    detect_titles_for_italics,
    format_references_section,
)
from .layouts import (  # noqa: F401
    DEFAULT_LAYOUT_KEY,
    LAYOUT_PROFILES,
    validate_layout_key,
)

__all__ = [
    'add_cover_page',
    'add_doctor_signature_page',
    'add_footer_all_pages',
    'add_header_for_remaining_pages',
    'format_quesitos_section',
    'format_physical_exam_section',
    'apply_section_heading_style',
    'detect_titles_for_italics',
    'format_references_section',
    'DEFAULT_LAYOUT_KEY',
    'LAYOUT_PROFILES',
    'validate_layout_key',
]


