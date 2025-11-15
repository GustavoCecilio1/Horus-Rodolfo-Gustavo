"""
Helper centralizado para pronomes, artigos e referências de gênero.

Fornece funções reutilizáveis para todos os agentes:
- Pronomes de tratamento (Sr./Sra.)
- Artigos (o/a, um/uma)
- Referências de gênero (periciando/pericianda)
- Inferência de gênero por nome

Uso em agentes:
    from utils.gender_helper import get_pronome_tratamento, get_artigo

    sexo = medical_data.identificacao.sexo  # 'M' ou 'F'
    pronome = get_pronome_tratamento(sexo)  # "Sr." ou "Sra."
    artigo = get_artigo(sexo)  # "o" ou "a"
"""

from typing import Optional
import re


# Mapa de nomes tipicamente masculinos e femininos (para inferência)
NOMES_FEMININOS = {
    'aricilene', 'maria', 'patricia', 'barbara', 'fernanda', 'paula', 'sandra',
    'beatriz', 'carolina', 'diana', 'elena', 'francisca', 'gabriela', 'helena',
    'iris', 'jessica', 'karen', 'laura', 'marisa', 'natalia', 'olivia', 'patricia',
    'quézia', 'rosana', 'simone', 'tatiana', 'ursula', 'vanessa', 'williane',
    'ximena', 'yara', 'zelia', 'ana', 'bruna', 'camila', 'daiane', 'elaine',
    'fabiana', 'giselda', 'helen', 'inês', 'jaqueline', 'karla', 'lilian',
    'magda', 'nina', 'olga', 'priscila', 'rafaela', 'soraya', 'tania', 'urania',
    'vera', 'wanda', 'xenia', 'yasmin', 'zelia', 'josefa', 'josefina'
}

NOMES_MASCULINOS = {
    'joão', 'josé', 'antonio', 'carlos', 'francisco', 'paulo', 'jorge', 'luis',
    'manuel', 'felipe', 'joão', 'miguel', 'norberto', 'octavio', 'pedro', 'quentin',
    'ricardo', 'sergio', 'teodoro', 'umberto', 'valter', 'walter', 'xavier', 'yuri',
    'zacarias', 'adolfo', 'benedito', 'cláudio', 'davi', 'elias', 'fernando',
    'garcia', 'heraldo', 'ivo', 'jairo', 'kléber', 'leonardo', 'mário', 'nelson',
    'onofre', 'palmiro', 'quirino', 'roberto', 'silvio', 'tarcísio', 'ulisses',
    'valério', 'willian', 'xerxes', 'yao', 'zélio', 'manoel'
}


def infer_gender_from_name(nome: str) -> Optional[str]:
    """
    Infere gênero do nome (heurística simples).

    Args:
        nome: Nome completo ou primeiro nome

    Returns:
        'M' para masculino, 'F' para feminino, None se indeterminado

    Exemplo:
        >>> infer_gender_from_name("Maria Silva")
        'F'
        >>> infer_gender_from_name("João Santos")
        'M'
    """
    if not nome:
        return None

    # Extrair primeiro nome
    primeiro_nome = nome.strip().split()[0].lower()

    # Remover acentos básicos para comparação
    primeiro_nome_clean = (
        primeiro_nome
        .replace('á', 'a').replace('à', 'a').replace('ã', 'a').replace('â', 'a')
        .replace('é', 'e').replace('ê', 'e')
        .replace('í', 'i')
        .replace('ó', 'o').replace('õ', 'o').replace('ô', 'o')
        .replace('ú', 'u')
    )

    if primeiro_nome_clean in NOMES_FEMININOS:
        return 'F'
    elif primeiro_nome_clean in NOMES_MASCULINOS:
        return 'M'

    # Heurística: termina em -a é provavelmente feminino
    if primeiro_nome_clean.endswith('a'):
        return 'F'

    # Default: masculino (conservador)
    return 'M'


def get_pronome_tratamento(sexo: Optional[str]) -> str:
    """
    Retorna pronome de tratamento correto.

    Args:
        sexo: 'M' (masculino), 'F' (feminino), ou None

    Returns:
        "Sr." para masculino, "Sra." para feminino

    Exemplo:
        >>> get_pronome_tratamento('F')
        'Sra.'
        >>> get_pronome_tratamento('M')
        'Sr.'
    """
    if sexo == 'F':
        return 'Sra.'
    return 'Sr.'  # Default masculino


def get_artigo(sexo: Optional[str]) -> str:
    """
    Retorna artigo definido correto (singular).

    Args:
        sexo: 'M' (masculino), 'F' (feminino), ou None

    Returns:
        "a" para feminino, "o" para masculino

    Exemplo:
        >>> get_artigo('F')
        'a'
        >>> get_artigo('M')
        'o'
    """
    if sexo == 'F':
        return 'a'
    return 'o'  # Default masculino


def get_artigo_indefinido(sexo: Optional[str]) -> str:
    """
    Retorna artigo indefinido correto (singular).

    Args:
        sexo: 'M' (masculino), 'F' (feminino), ou None

    Returns:
        "uma" para feminino, "um" para masculino

    Exemplo:
        >>> get_artigo_indefinido('F')
        'uma'
        >>> get_artigo_indefinido('M')
        'um'
    """
    if sexo == 'F':
        return 'uma'
    return 'um'  # Default masculino


def get_periciando_a(sexo: Optional[str]) -> str:
    """
    Retorna palavra "periciando" ou "pericianda" conforme gênero.

    Args:
        sexo: 'M' (masculino), 'F' (feminino), ou None

    Returns:
        "pericianda" para feminino, "periciando" para masculino

    Exemplo:
        >>> get_periciando_a('F')
        'pericianda'
        >>> get_periciando_a('M')
        'periciando'
    """
    if sexo == 'F':
        return 'pericianda'
    return 'periciando'  # Default masculino


def get_adjetivo_masculino_feminino(sexo: Optional[str], masculino: str, feminino: str) -> str:
    """
    Retorna adjetivo flexionado conforme gênero.

    Args:
        sexo: 'M' (masculino), 'F' (feminino), ou None
        masculino: Forma masculina do adjetivo
        feminino: Forma feminina do adjetivo

    Returns:
        Forma feminina se sexo='F', senão forma masculina

    Exemplo:
        >>> get_adjetivo_masculino_feminino('F', 'portador', 'portadora')
        'portadora'
    """
    if sexo == 'F':
        return feminino
    return masculino  # Default masculino


def get_profissao_padrao(profissao: Optional[str]) -> str:
    """
    Retorna profissão ou 'serviços gerais' se não especificada.

    Conforme feedback do validador médico perito (Caso Haroldo, 02/Nov/2025):
    "em situações onde não tem a função específica, deverá informar que
    exercia a função 'serviços gerais'"

    Args:
        profissao: Profissão informada ou None

    Returns:
        Profissão original ou "serviços gerais" se vazia/não especificada

    Exemplo:
        >>> get_profissao_padrao(None)
        'serviços gerais'
        >>> get_profissao_padrao("não especificada")
        'serviços gerais'
        >>> get_profissao_padrao("mecânico")
        'mecânico'
    """
    if not profissao:
        return "serviços gerais"

    profissao_clean = profissao.strip().lower()

    # Lista de expressões que indicam profissão não especificada
    termos_nao_especificada = [
        "não especificada",
        "nao especificada",
        "não informada",
        "nao informada",
        "não consta",
        "nao consta",
        "sem informação",
        "sem informacao",
        ""
    ]

    if profissao_clean in termos_nao_especificada:
        return "serviços gerais"

    return profissao


def formatar_referencia_periciando(nome: str, sexo: Optional[str]) -> str:
    """
    Formata referência ao periciando/pericianda com pronome e artigo corretos.

    Args:
        nome: Nome da pessoa
        sexo: 'M', 'F', ou None

    Returns:
        Referência formatada (ex: "o Sr. João Silva" ou "a Sra. Maria Silva")

    Exemplo:
        >>> formatar_referencia_periciando("Maria Silva", 'F')
        'a Sra. Maria Silva'
        >>> formatar_referencia_periciando("João Santos", 'M')
        'o Sr. João Santos'
    """
    artigo = get_artigo(sexo)
    pronome = get_pronome_tratamento(sexo)
    return f"{artigo} {pronome} {nome}"


def formatar_conclusao_direito_beneficio(nome: str, sexo: Optional[str]) -> str:
    """
    Formata conclusão com verbo e preposição corretos para gênero.

    Args:
        nome: Nome da pessoa
        sexo: 'M', 'F', ou None

    Returns:
        Texto de conclusão (ex: "o Sr. X FAZ JUS" ou "a Sra. Y FAZ JUS")

    Exemplo:
        >>> formatar_conclusao_direito_beneficio("Maria", 'F')
        'a Sra. Maria FAZ JUS'
    """
    referencia = formatar_referencia_periciando(nome, sexo)
    return f"{referencia} FAZ JUS"


# Aliases úteis
get_pronome = get_pronome_tratamento
get_art = get_artigo
get_pers = get_periciando_a


def validate_gender_consistency(nome: str, sexo: str, texto: str) -> tuple[bool, list[str]]:
    """
    NOVO V3.5 - Valida consistência de gênero em todo o texto do laudo.

    Args:
        nome: Nome do paciente
        sexo: 'M' ou 'F'
        texto: Texto completo para validar

    Returns:
        Tupla (é_valido, lista_de_erros)

    Erros detectados:
    - "O Sra." ou "A Sr." (artigo + pronome incompatível)
    - Verbo conjugado incorretamente ("foi avaliado" para feminino)
    - "periciando" quando deveria ser "pericianda"

    Raises:
        ValueError: Se houver inconsistências graves de gênero
    """
    erros = []
    texto_lower = texto.lower()

    if sexo == 'F':
        # Validação para feminino
        # Erro tipo 1: "O Sra." (artigo masculino + pronome feminino)
        if 'o sra.' in texto_lower:
            erros.append("ERRO CRÍTICO: 'O Sra.' deve ser 'A Sra.'")

        # Erro tipo 2: Verbos masculinos para mulher
        primeiro_nome = nome.split()[0] if nome else ""

        # Padrões de verbo masculino após nome feminino
        verbos_masculinos = [
            f'sra. {primeiro_nome.lower()}.*foi avaliado',
            f'pericianda.*foi avaliado',
            f'sra\\..*foi submetido',
            f'sra\\..*foi internado',
            f'sra\\..*foi operado',
            f'sra\\..*está incapacitado',
            f'ela.*foi avaliado'
        ]

        import re
        for padrao in verbos_masculinos:
            if re.search(padrao, texto_lower):
                erros.append(f"ERRO: Verbo masculino usado para paciente feminina: {padrao}")

        # Erro tipo 3: "periciando" ao invés de "pericianda"
        if 'o periciando' in texto_lower and 'pericianda' not in texto_lower:
            erros.append("ERRO: Usar 'pericianda' ao invés de 'periciando' para mulher")

        # Erro tipo 4: "portador" ao invés de "portadora"
        if 'é portador' in texto_lower:
            erros.append("ERRO: Usar 'portadora' ao invés de 'portador' para mulher")

    elif sexo == 'M':
        # Validação para masculino
        # Erro tipo 1: "A Sr." (artigo feminino + pronome masculino)
        if 'a sr.' in texto_lower and 'a sra.' not in texto_lower:
            erros.append("ERRO CRÍTICO: 'A Sr.' deve ser 'O Sr.'")

        # Erro tipo 2: Verbos femininos para homem
        primeiro_nome = nome.split()[0] if nome else ""

        verbos_femininos = [
            f'sr. {primeiro_nome.lower()}.*foi avaliada',
            f'periciando.*foi avaliada',
            f'sr\\..*foi submetida',
            f'sr\\..*foi internada',
            f'sr\\..*foi operada',
            f'sr\\..*está incapacitada',
            f'ele.*foi avaliada'
        ]

        import re
        for padrao in verbos_femininos:
            if re.search(padrao, texto_lower):
                erros.append(f"ERRO: Verbo feminino usado para paciente masculino: {padrao}")

        # Erro tipo 3: "pericianda" ao invés de "periciando"
        if 'a pericianda' in texto_lower and 'periciando' not in texto_lower:
            erros.append("ERRO: Usar 'periciando' ao invés de 'pericianda' para homem")

        # Erro tipo 4: "portadora" ao invés de "portador"
        if 'é portadora' in texto_lower:
            erros.append("ERRO: Usar 'portador' ao invés de 'portadora' para homem")

    # Retornar resultado
    is_valid = len(erros) == 0

    # Se houver erros críticos, lançar exceção
    if erros and any('CRÍTICO' in e for e in erros):
        raise ValueError(f"Inconsistências críticas de gênero detectadas:\n" + "\n".join(erros))

    return is_valid, erros


def fix_gender_text(texto: str, sexo: str) -> str:
    """
    NOVO V3.5 - Corrige automaticamente erros comuns de gênero no texto.

    Args:
        texto: Texto para corrigir
        sexo: 'M' ou 'F'

    Returns:
        Texto corrigido
    """
    if sexo == 'F':
        # Correções para feminino
        texto = texto.replace('O Sra.', 'A Sra.')
        texto = texto.replace('o Sra.', 'a Sra.')
        texto = texto.replace('foi avaliado', 'foi avaliada')
        texto = texto.replace('foi submetido', 'foi submetida')
        texto = texto.replace('foi internado', 'foi internada')
        texto = texto.replace('foi operado', 'foi operada')
        texto = texto.replace('está incapacitado', 'está incapacitada')
        texto = texto.replace('pelo periciando', 'pela pericianda')
        texto = texto.replace('o periciando', 'a pericianda')
        texto = texto.replace('O periciando', 'A pericianda')
        texto = texto.replace('é portador', 'é portadora')

    elif sexo == 'M':
        # Correções para masculino
        texto = texto.replace('A Sr.', 'O Sr.')
        texto = texto.replace('a Sr.', 'o Sr.')
        texto = texto.replace('foi avaliada', 'foi avaliado')
        texto = texto.replace('foi submetida', 'foi submetido')
        texto = texto.replace('foi internada', 'foi internado')
        texto = texto.replace('foi operada', 'foi operado')
        texto = texto.replace('está incapacitada', 'está incapacitado')
        texto = texto.replace('pela pericianda', 'pelo periciando')
        texto = texto.replace('a pericianda', 'o periciando')
        texto = texto.replace('A pericianda', 'O periciando')
        texto = texto.replace('é portadora', 'é portador')

    return texto


_PRESERVE_ACRONYMS = {
    'CID', 'CRM', 'CPF', 'RG', 'INSS', 'SUS', 'OMS', 'SBOT', 'CFM', 'CNJ',
    'SUS', 'OMS', 'SBOT', 'CFM', 'CNJ', 'INMETRO', 'CRO', 'CREFITO', 'CREF',
    'DR', 'DRA', 'DRS', 'FAPESP', 'UF', 'CRM-SP'
}

_WORDS_TO_FORCE_LOWER = {
    'não', 'nao', 'falta', 'faltam', 'faltando', 'faltar', 'dor', 'dores',
    'dificuldade', 'dificuldades', 'sente', 'sentindo', 'sentem', 'tem', 'tendo',
    'perdeu', 'perdem', 'perdendo', 'mantém', 'mantem', 'mantendo', 'permanece',
    'realiza', 'realizando', 'refere', 'referindo', 'apresenta', 'apresentando',
    'necessita', 'necessitando', 'utiliza', 'utilizando', 'usa', 'usando',
    'limitação', 'limitações', 'limitacoes', 'limitacao', 'redução', 'reducoes',
    'redução', 'reduzida', 'reduzido', 'mobilidade', 'resistência', 'resistencia',
    'peso', 'esforço', 'esforços', 'movimento', 'movimentos', 'rigidez',
    'o', 'a', 'e', 'do', 'da', 'dos', 'das', 'de', 'no', 'na', 'nos', 'nas',
    'ao', 'aos', 'à', 'às', 'com', 'para', 'sobre', 'em'
}


def normalize_sentence_case(texto: Optional[str]) -> Optional[str]:
    """Normaliza capitalização mantendo siglas e nomes próprios."""

    if texto is None:
        return None

    texto_limpo = texto.strip()
    if not texto_limpo:
        return texto_limpo

    tokens = re.split(r'(\W+)', texto_limpo)
    resultado: list[str] = []

    sentence_start = True
    after_separator = False

    for token in tokens:
        if not token:
            continue

        if re.match(r'^\W+$', token):
            resultado.append(token)

            stripped = token.strip().lower()
            if any(p in token for p in '.!?'):
                sentence_start = True
                after_separator = False
            elif any(p in token for p in ',;:'):
                after_separator = True
            elif stripped in {'e', 'ou'}:
                after_separator = True
            else:
                after_separator = False
            continue

        clean_upper = re.sub(r'[^A-Za-zÀ-ÖØ-öø-ÿ]', '', token).upper()
        lower_token = token.lower()

        if clean_upper in _PRESERVE_ACRONYMS:
            if token.isupper():
                resultado.append(token)
            elif token.islower():
                resultado.append(clean_upper)
            else:
                resultado.append(token)
        elif token.isupper() and len(clean_upper) > 1:
            resultado.append(lower_token)
        elif sentence_start:
            resultado.append(lower_token.capitalize())
        elif after_separator or lower_token in _WORDS_TO_FORCE_LOWER:
            resultado.append(lower_token)
        else:
            resultado.append(token)

        sentence_start = False
        after_separator = False

    return ''.join(resultado)
