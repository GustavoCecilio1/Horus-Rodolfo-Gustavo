"""Perfis de layout para formatação DOCX.

Mantemos os estilos fora do pipeline principal até aprovação formal.
"""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class LayoutProfile:
    """Configuração visual aplicada ao documento DOCX."""

    key: str
    display_name: str
    body_font: str
    heading_color_rgb: Tuple[int, int, int]
    line_spacing: float
    description: str
    body_font_size: int = 12
    margins_inches: Optional[Tuple[float, float, float, float]] = None


# Tonalidade solicitada (azul metálico suave)
METALLIC_BLUE_RGB: Tuple[int, int, int] = (44, 82, 130)


LAYOUT_PROFILES: dict[str, LayoutProfile] = {
    'classic': LayoutProfile(
        key='classic',
        display_name='Clássico Artemis',
        body_font='Times New Roman',
        heading_color_rgb=(0, 0, 255),
        line_spacing=1.5,
        description='Layout atual em produção. Mantido como padrão até nova aprovação.',
    ),
    'modern': LayoutProfile(
        key='modern',
        display_name='Moderno Azul Metálico',
        body_font='Calibri',
        heading_color_rgb=METALLIC_BLUE_RGB,
        line_spacing=1.6,
        description='Destaques em azul metálico com espaçamento levemente maior.',
        margins_inches=(1.0, 1.2, 1.0, 1.0),
    ),
    'minimal': LayoutProfile(
        key='minimal',
        display_name='Minimalista Cinza Grafite',
        body_font='Garamond',
        heading_color_rgb=(64, 64, 64),
        line_spacing=1.4,
        description='Versão minimalista para parecer executivo, com fontes serifadas.',
        margins_inches=(1.0, 1.2, 1.0, 1.0),
    ),
}


DEFAULT_LAYOUT_KEY = 'classic'


def validate_layout_key(layout_key: str) -> None:
    if layout_key not in LAYOUT_PROFILES:
        valid = ', '.join(LAYOUT_PROFILES.keys())
        raise ValueError(f'Layout desconhecido: {layout_key!r}. Válidos: {valid}')

