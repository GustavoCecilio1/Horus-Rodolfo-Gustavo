"""
Utilitário para extrair menções a partes do corpo e lateralidade
de um texto de laudo.
"""

import re
from typing import Dict, Set

# --- MAPEAMENTO DE PALAVRAS-CHAVE ---

# Palavras-chave para lateralidade
LATERALIDADE_DIREITO = r'\b(direito|direita|d\.?)\b'
LATERALIDADE_ESQUERDO = r'\b(esquerdo|esquerda|e\.?)\b'

# Palavras-chave para membros (simplificado)
MEMBROS_SUPERIORES = r'\b(ombro|braço|cotovelo|punho|mão|mãos|dedos|clavícula|úmero|radio|ulna|manguito|supraespinhoso|mmss)\b'
MEMBROS_INFERIORES = r'\b(quadril|fêmur|joelho|perna|tornozelo|pé|pés|calcâneo|tíbia|fíbula|patela|menisco|ligamento|mmii)\b'

def extract_body_parts(text: str) -> Dict[str, int]:
    """
    Analisa o texto e retorna um dicionário com a contagem de menções
    a lateralidade e tipos de membros.

    Args:
        text (str): O texto completo do laudo.

    Returns:
        Dict[str, int]: Um dicionário com as contagens.
            ex: {"direito": 2, "esquerdo": 1, "membros_superiores": 3, "membros_inferiores": 1}
    """
    if not text:
        return {}

    text_lower = text.lower()
    
    # Compila os padrões de regex
    re_direito = re.compile(LATERALIDADE_DIREITO, re.IGNORECASE)
    re_esquerdo = re.compile(LATERALIDADE_ESQUERDO, re.IGNORECASE)
    re_superior = re.compile(MEMBROS_SUPERIORES, re.IGNORECASE)
    re_inferior = re.compile(MEMBROS_INFERIORES, re.IGNORECASE)

    # Encontra todas as ocorrências
    # Usamos contagem total para ver a ênfase.
    
    counts = {
        "direito": len(re.findall(re_direito, text_lower)),
        "esquerdo": len(re.findall(re_esquerdo, text_lower)),
        "membros_superiores": len(re.findall(re_superior, text_lower)),
        "membros_inferiores": len(re.findall(re_inferior, text_lower)),
    }

    return counts

if __name__ == "__main__":
    # Teste rápido do extrator
    test_text_contrasting = """
    Paciente deu entrada com dor no ombro esquerdo (MSE).
    Rx de ombro E mostrou fratura.
    Foi realizada cirurgia.
    Na alta, relatou dor também no ombro direito.
    """
    
    test_text_mixed = """
    Sofreu queda, com fratura do punho direito.
    Também evoluiu com dor no joelho E.
    """
    
    test_text_carlinete = """
    RELATÓRIO DE ALTA: FRATURA/LUXAÇÃO DO ÚMERO PROXIMAL DIREITO - FRATURA CONSOLIDADA
    RELATÓRIO DE ALTA: FRATURA/LUXAÇÃO ANTERIOR DO OMBRO ESQUERDO - CID: S43.0
    Resumo Clínico: DOR INTENSA MSE OMBRO ESQUERDO
    RX: FRATURA FECHADA OMBRO E
    """

    print("--- Teste 1 (Contraste D/E) ---")
    print(extract_body_parts(test_text_contrasting))
    # Esperado: {'direito': 1, 'esquerdo': 2, 'membros_superiores': 3, 'membros_inferiores': 0}

    print("\n--- Teste 2 (Misto Sup/Inf) ---")
    print(extract_body_parts(test_text_mixed))
    # Esperado: {'direito': 1, 'esquerdo': 1, 'membros_superiores': 1, 'membros_inferiores': 1}

    print("\n--- Teste 3 (Caso Carlinete) ---")
    print(extract_body_parts(test_text_carlinete))
    # Esperado: {'direito': 1, 'esquerdo': 3, 'membros_superiores': 4, 'membros_inferiores': 0}
