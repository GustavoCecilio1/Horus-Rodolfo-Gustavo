"""
Validador de consistência entre seções do laudo.

Correção 2 do validador médico perito (Caso Haroldo, 02/Nov/2025):
"neste caso na discussão informou que o periciando atua com trabalho rural,
porem, na conclusao e historico informou que a atividade não estava especificada"

Garante que informações-chave (profissão, datas, diagnósticos) sejam
consistentes em todas as seções do laudo.
"""

from typing import Dict, List, Optional
import re


def extract_profession_from_text(text: str) -> Optional[str]:
    """
    Extrai menção de profissão de um texto de laudo.

    Procura padrões como:
    - "exercia a função de X"
    - "profissão X"
    - "trabalho X"
    - "atividade X"

    Args:
        text: Texto da seção (História, Discussão, Conclusão)

    Returns:
        Profissão extraída ou None se não encontrada
    """
    if not text:
        return None

    text_lower = text.lower()

    # Padrões de menção de profissão
    patterns = [
        r"exercia a função de ([^.,;]+)",
        r"profissão ([^.,;]+)",
        r"atividade ([^.,;]+)",
        r"trabalho ([^.,;]+)",
        r"atua(?:ndo)? (?:como|em) ([^.,;]+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            profissao = match.group(1).strip()
            # Limpar palavras de ligação
            profissao = profissao.replace(" e ", " ").strip()
            return profissao

    return None


def validate_profession_consistency(
    history_text: str,
    discussion_text: Optional[str],
    conclusion_text: str
) -> Dict[str, any]:
    """
    Valida se a profissão é consistente entre História, Discussão e Conclusão.

    Args:
        history_text: Texto da seção HISTÓRICO
        discussion_text: Texto da seção DISCUSSÃO (opcional)
        conclusion_text: Texto da seção CONCLUSÃO

    Returns:
        Dict com:
        - is_valid: bool
        - professions_found: Dict[str, str] com profissões por seção
        - errors: List[str] com descrição dos erros
        - severity: "BLOQUEANTE" se inconsistente
    """
    professions = {}

    # Extrair profissão de cada seção
    if history_text:
        professions["historia"] = extract_profession_from_text(history_text)

    if discussion_text:
        professions["discussao"] = extract_profession_from_text(discussion_text)

    if conclusion_text:
        professions["conclusao"] = extract_profession_from_text(conclusion_text)

    # Remover None values
    professions_clean = {k: v for k, v in professions.items() if v}

    errors = []

    # Se não encontrou nenhuma profissão, OK (pode não ter menção explícita)
    if not professions_clean:
        return {
            "is_valid": True,
            "professions_found": professions,
            "errors": [],
            "severity": None
        }

    # Se só encontrou em uma seção, OK
    if len(professions_clean) == 1:
        return {
            "is_valid": True,
            "professions_found": professions,
            "errors": [],
            "severity": None
        }

    # Verificar se todas as profissões são iguais
    unique_professions = set(professions_clean.values())

    if len(unique_professions) > 1:
        # INCONSISTÊNCIA DETECTADA
        errors.append(
            f"INCONSISTÊNCIA DE PROFISSÃO entre seções:\n"
            f"  - História: '{professions.get('historia', 'N/A')}'\n"
            f"  - Discussão: '{professions.get('discussao', 'N/A')}'\n"
            f"  - Conclusão: '{professions.get('conclusao', 'N/A')}'\n"
            f"AÇÃO REQUERIDA: Revisar e padronizar a profissão em todas as seções."
        )

        return {
            "is_valid": False,
            "professions_found": professions,
            "errors": errors,
            "severity": "BLOQUEANTE"
        }

    # Tudo OK
    return {
        "is_valid": True,
        "professions_found": professions,
        "errors": [],
        "severity": None
    }


def normalize_profession_for_comparison(profissao: str) -> str:
    """
    Normaliza profissão para comparação (lowercase, sem acentos, sem espaços duplos).

    Args:
        profissao: Profissão original

    Returns:
        Profissão normalizada para comparação
    """
    import unicodedata

    normalized = unicodedata.normalize('NFD', profissao.lower())
    normalized = ''.join(ch for ch in normalized if unicodedata.category(ch) != 'Mn')
    normalized = ' '.join(normalized.split())  # Remove espaços duplos

    return normalized


def are_professions_equivalent(prof1: str, prof2: str) -> bool:
    """
    Verifica se duas profissões são equivalentes (considerando variações aceitáveis).

    Args:
        prof1: Primeira profissão
        prof2: Segunda profissão

    Returns:
        True se equivalentes, False se inconsistentes
    """
    if not prof1 or not prof2:
        return True  # Se uma é None, não há inconsistência

    norm1 = normalize_profession_for_comparison(prof1)
    norm2 = normalize_profession_for_comparison(prof2)

    # Exatamente iguais
    if norm1 == norm2:
        return True

    # Variações aceitáveis
    acceptable_variations = [
        ("servicos gerais", "serviços gerais"),
        ("aux serv gerais", "auxiliar de servicos gerais"),
        ("motorista", "condutor"),
        ("pedreiro", "servente de pedreiro"),
    ]

    for var1, var2 in acceptable_variations:
        if (norm1 == var1 and norm2 == var2) or (norm1 == var2 and norm2 == var1):
            return True

    # Inconsistente
    return False
