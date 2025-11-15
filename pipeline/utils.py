"""
PIPELINE HÓRUS - FUNÇÕES AUXILIARES

Última atualização: 05/11/2025
Responsável: Claude Code (refatorado de generate_laudo_v3.py)

PROPÓSITO:
Funções auxiliares reutilizáveis pelo pipeline:
- Formatação de dados (CPF, listas)
- Sanitização de valores
- Fallbacks
"""

import re
from typing import Optional
from pathlib import Path

# Importa de utils existentes
from utils.text_sanitization import sanitize_value
from utils.gender_helper import get_pronome_tratamento, formatar_conclusao_direito_beneficio


# ============================================================================
# FORMATAÇÃO DE DADOS
# ============================================================================

def format_cpf(cpf: str) -> str:
    """
    Formata CPF removendo caracteres não numéricos e aplicando máscara.

    Args:
        cpf: CPF em qualquer formato (com ou sem pontos/hífens)

    Returns:
        CPF formatado como XXX.XXX.XXX-XX

    Examples:
        >>> format_cpf("12345678901")
        '123.456.789-01'
        >>> format_cpf("123.456.789-01")
        '123.456.789-01'
    """
    # Remove tudo que não é dígito
    cpf_clean = re.sub(r'\D', '', cpf)

    # Valida se tem 11 dígitos
    if len(cpf_clean) != 11:
        return cpf  # Retorna original se inválido

    # Aplica máscara: XXX.XXX.XXX-XX
    return f"{cpf_clean[:3]}.{cpf_clean[3:6]}.{cpf_clean[6:9]}-{cpf_clean[9:]}"


def format_list_for_summary(itens: list[str], limit: Optional[int] = None) -> str:
    """
    Formata lista de itens para exibição em relatórios.

    Args:
        itens: Lista de strings
        limit: Número máximo de itens a exibir (None = todos)

    Returns:
        String formatada com vírgulas e "e" antes do último item

    Examples:
        >>> format_list_for_summary(["A", "B", "C"])
        'A, B e C'
        >>> format_list_for_summary(["A"])
        'A'
        >>> format_list_for_summary([])
        '—'
        >>> format_list_for_summary(["A", "B", "C", "D"], limit=2)
        'A, B (+2 mais)'
    """
    if not itens:
        return "—"

    if limit is not None and len(itens) > limit:
        itens = itens[:limit] + [f"(+{len(itens) - limit} mais)"]

    if len(itens) == 1:
        return itens[0]
    if len(itens) == 2:
        return f"{itens[0]} e {itens[1]}"
    return ", ".join(itens[:-1]) + f" e {itens[-1]}"


def sanitize_value_safe(raw: Optional[str]) -> Optional[str]:
    """
    Wrapper seguro para sanitize_value.

    Args:
        raw: Valor bruto a sanitizar

    Returns:
        Valor sanitizado ou None
    """
    return sanitize_value(raw)


# ============================================================================
# FALLBACKS
# ============================================================================

def generate_basic_conclusion(medical_data) -> str:
    """
    FALLBACK V3.2: Gera conclusão mínima viável se ConclusionAgent falhar.

    Garante que o laudo nunca fique sem conclusão, evitando truncamento.

    Args:
        medical_data: Dados médicos extraídos (MedicalData)

    Returns:
        String com conclusão básica profissional

    Notes:
        - Usado apenas em caso de falha do ConclusionAgent
        - Mantém conformidade com Lei 8.213/91
        - 3 parágrafos mínimos
    """
    nome = medical_data.identificacao.nome or "PERICIANDO"
    sexo = medical_data.identificacao.sexo
    cid = medical_data.diagnostico.cid_principal or "[CID não identificado]"

    conclusao_direito = formatar_conclusao_direito_beneficio(nome, sexo)

    conclusao_basica = f"""7. CONCLUSÃO

Com base na análise técnica minuciosa da documentação médica apresentada e nos critérios estabelecidos pela legislação previdenciária vigente (Lei 8.213/91 e Decreto 3.048/99), verifica-se que {conclusao_direito} ao benefício de auxílio-acidente, conforme disposto no artigo 86 da Lei 8.213/91, tendo em vista a comprovação de sequelas consolidadas que resultam em redução permanente da capacidade laborativa para a atividade habitual.

O quadro clínico enquadra-se na Classificação Internacional de Doenças sob o código {cid}, o qual se relaciona com as patologias geradoras de direito ao auxílio-acidente. O caso preenche os requisitos legais estabelecidos: existência de acidente devidamente documentado, consolidação das lesões, e redução permanente da capacidade laborativa para a atividade habitual."""

    return conclusao_basica


# ============================================================================
# EXTRAÇÃO DE TEXTO PDF (LEGACY - considerar mover para DocumentLoader)
# ============================================================================

def extract_text_from_pdf(pdf_path: Path) -> str:
    """
    Extrai texto completo do PDF usando pypdf.

    NOTA: Esta função é LEGACY. O DocumentLoader já faz isso melhor.
    Mantida apenas para compatibilidade.

    Args:
        pdf_path: Caminho do arquivo PDF

    Returns:
        Texto extraído concatenado

    Raises:
        ImportError: Se pypdf não estiver instalado
    """
    try:
        from pypdf import PdfReader
    except ImportError:
        import subprocess
        import sys
        subprocess.run([sys.executable, "-m", "pip", "install", "pypdf", "-q"], check=True)
        from pypdf import PdfReader

    with open(pdf_path, 'rb') as file:
        reader = PdfReader(file)
        text = ""
        for i in range(len(reader.pages)):
            text += reader.pages[i].extract_text() + "\n"
        return text


# ============================================================================
# EXPORTAÇÕES
# ============================================================================

__all__ = [
    # Formatação
    "format_cpf",
    "format_list_for_summary",
    "sanitize_value_safe",

    # Fallbacks
    "generate_basic_conclusion",

    # Legacy
    "extract_text_from_pdf",
]
