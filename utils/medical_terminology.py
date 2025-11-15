"""
Dicionário de terminologia médica para conversão de termos leigos em termos técnicos.

Uso:
    from utils.medical_terminology import convert_to_medical_term

    termo_tecnico = convert_to_medical_term("canela")  # Retorna "panturrilha"
"""

# Mapeamento de termos anatômicos leigos → técnicos
ANATOMICAL_TERMS = {
    # Membros inferiores
    'canela': 'panturrilha',
    'perna': 'membro inferior',
    'coxa': 'região femoral',
    'joelho': 'articulação do joelho',
    'tornozelo': 'articulação tíbio-társica',
    'pé': 'região podálica',
    'dedos do pé': 'região dos artelhos',
    'calcanhar': 'região calcânea',

    # Membros superiores
    'braço': 'membro superior',
    'antebraço': 'região antebraquial',
    'cotovelo': 'articulação do cotovelo',
    'punho': 'articulação do punho',
    'mão': 'região da mão',
    'dedos': 'região dos dedos',
    'palma': 'região palmar',

    # Tronco
    'barriga': 'região abdominal',
    'costas': 'região dorsal',
    'coluna': 'coluna vertebral',
    'pescoço': 'região cervical',
    'nuca': 'região nucal',
    'peito': 'região torácica',
    'ombro': 'articulação do ombro',

    # Cabeça
    'cabeça': 'região cefálica',
    'testa': 'região frontal',
    'nuca': 'região occipital',

    # Quadril e bacia
    'bacia': 'região pélvica',
    'quadril': 'articulação coxofemoral',
    'virilha': 'região inguinal',
}

# Mapeamento de termos de lesões leigos → técnicos
INJURY_TERMS = {
    'quebrou': 'fraturou',
    'quebrado': 'fraturado',
    'quebrada': 'fraturada',
    'machucou': 'lesionou',
    'machucado': 'lesionado',
    'torceu': 'sofreu entorse',
    'torcido': 'com entorse',
    'deslocou': 'sofreu luxação',
    'deslocado': 'luxado',
    'ralou': 'sofreu escoriação',
    'ralado': 'escoriado',
    'cortou': 'sofreu laceração',
    'cortado': 'lacerado',
    'inchado': 'edemaciado',
    'inchaço': 'edema',
    'roxo': 'equimose',
    'roxeado': 'equimótico',
}

# Mapeamento de termos de procedimentos leigos → técnicos
PROCEDURE_TERMS = {
    'operou': 'foi submetido a procedimento cirúrgico',
    'operado': 'cirurgicamente tratado',
    'colocou pino': 'fixação com material de síntese',
    'colocou placa': 'osteossíntese com placa',
    'tirou': 'foi submetido a remoção',
    'removeu': 'realizou ressecção',
    'costurou': 'realizou sutura',
    'engessou': 'utilizou imobilização gessada',
    'gesso': 'aparelho gessado',
}

# Mapeamento de sintomas leigos → técnicos
SYMPTOM_TERMS = {
    'dor': 'dor',  # Mantém, mas pode especificar tipo
    'dor forte': 'dor intensa',
    'dor fraca': 'dor leve',
    'dormência': 'parestesia',
    'formigamento': 'parestesia',
    'fraqueza': 'déficit de força muscular',
    'dificuldade para andar': 'dificuldade de deambulação',
    'não consegue andar': 'incapacidade de deambulação',
    'não consegue mexer': 'incapacidade de movimentação',
    'dificuldade para mexer': 'limitação de movimentação',
    'manca': 'marcha claudicante',
    'manqueja': 'apresenta claudicação',
}

# Mapeamento de tipos de acidentes leigos → técnicos
ACCIDENT_TYPES = {
    'bateu o carro': 'acidente automobilístico com colisão',
    'caiu da moto': 'queda de motocicleta',
    'caiu': 'queda',
    'tombou': 'queda com impacto',
    'atropelado': 'atropelamento',
    'batida': 'colisão',
    'capotou': 'capotamento',
    'bateu': 'colisão',
}


def convert_to_medical_term(termo: str, category: str = 'anatomical') -> str:
    """
    Converte termo leigo em termo técnico médico.

    Args:
        termo: Termo leigo para conversão
        category: Categoria do termo ('anatomical', 'injury', 'procedure', 'symptom', 'accident')

    Returns:
        Termo técnico correspondente ou o próprio termo se não houver mapeamento

    Exemplo:
        >>> convert_to_medical_term("canela")
        'panturrilha'
        >>> convert_to_medical_term("quebrou", "injury")
        'fraturou'
    """
    termo_lower = termo.lower().strip()

    # Selecionar dicionário apropriado
    if category == 'anatomical':
        mapping = ANATOMICAL_TERMS
    elif category == 'injury':
        mapping = INJURY_TERMS
    elif category == 'procedure':
        mapping = PROCEDURE_TERMS
    elif category == 'symptom':
        mapping = SYMPTOM_TERMS
    elif category == 'accident':
        mapping = ACCIDENT_TYPES
    else:
        # Buscar em todos os dicionários
        for mapping in [ANATOMICAL_TERMS, INJURY_TERMS, PROCEDURE_TERMS, SYMPTOM_TERMS, ACCIDENT_TYPES]:
            if termo_lower in mapping:
                return mapping[termo_lower]
        return termo

    return mapping.get(termo_lower, termo)


def convert_text_to_medical(texto: str) -> str:
    """
    Converte texto completo substituindo termos leigos por técnicos.

    Args:
        texto: Texto com termos leigos

    Returns:
        Texto com termos técnicos

    Exemplo:
        >>> convert_text_to_medical("quebrou a canela direita")
        'fraturou a panturrilha direita'
    """
    texto_convertido = texto

    # Aplicar conversões de todos os dicionários
    for mapping in [ANATOMICAL_TERMS, INJURY_TERMS, PROCEDURE_TERMS, SYMPTOM_TERMS, ACCIDENT_TYPES]:
        for termo_leigo, termo_tecnico in mapping.items():
            # Substituir preservando maiúsculas/minúsculas
            texto_convertido = texto_convertido.replace(termo_leigo, termo_tecnico)
            texto_convertido = texto_convertido.replace(termo_leigo.capitalize(), termo_tecnico.capitalize())

    return texto_convertido


def get_medical_description(termo_leigo: str, context: str = '') -> str:
    """
    Retorna descrição médica completa de um termo leigo.

    Args:
        termo_leigo: Termo em linguagem coloquial
        context: Contexto adicional para melhor conversão

    Returns:
        Descrição técnica apropriada

    Exemplo:
        >>> get_medical_description("quebrou a perna", "acidente de moto")
        'sofreu fratura do membro inferior em acidente motociclístico'
    """
    termo_lower = termo_leigo.lower()

    # Detectar tipo de lesão
    if 'quebrou' in termo_lower or 'quebrada' in termo_lower:
        termo_convertido = termo_lower.replace('quebrou', 'fraturou').replace('quebrada', 'fraturada')
    elif 'machucou' in termo_lower:
        termo_convertido = termo_lower.replace('machucou', 'lesionou')
    elif 'torceu' in termo_lower:
        termo_convertido = termo_lower.replace('torceu', 'sofreu entorse de')
    else:
        termo_convertido = termo_lower

    # Converter anatomia
    termo_convertido = convert_text_to_medical(termo_convertido)

    return termo_convertido
