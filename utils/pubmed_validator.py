"""
Validador simples de PMID contra PubMed.

FILOSOFIA: Keep It Simple, Stupid (KISS)
- 1 função principal: validate_pmid()
- 1 API gratuita: NCBI E-utilities
- Sem cache, sem MCP, sem complexidade
- Fail-safe: erros de rede não bloqueiam laudo

AUTOR: Dr. Rodolfo Cecílio Filho
DATA: 26/10/2025
"""

import re
import requests
from typing import List, Tuple


def validate_pmid(pmid: str) -> bool:
    """
    Valida se PMID existe no PubMed via API gratuita NCBI E-utilities.

    Args:
        pmid: PMID de 8 dígitos (ex: "12345678")

    Returns:
        True se PMID existe no PubMed, False caso contrário

    Exemplos:
        >>> validate_pmid("38169319")  # PMID real
        True
        >>> validate_pmid("99999999")  # PMID inexistente
        False
        >>> validate_pmid("invalid")   # Formato inválido
        False

    Rate Limit:
        3 requisições/segundo (sem API key)
        Suficiente para laudos típicos (~2-3 PMIDs cada)
    """
    # Validação de formato (8 dígitos numéricos)
    if not isinstance(pmid, str) or not re.match(r'^\d{8}$', pmid):
        return False

    # Chamada à API NCBI E-utilities (gratuita, sem autenticação)
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    params = {
        "db": "pubmed",
        "id": pmid,
        "retmode": "json"
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        # Verificar se resultado contém o PMID
        # API retorna {"result": {"12345678": {...}}} se PMID existe
        # API retorna {"result": {}} se PMID NÃO existe
        return "result" in data and pmid in data["result"]

    except requests.exceptions.Timeout:
        # Timeout: API lenta, não bloquear laudo (fail-safe)
        print(f"⚠️  Timeout ao validar PMID {pmid} (assumindo válido)")
        return True

    except requests.exceptions.RequestException as e:
        # Erro de rede/API: não bloquear laudo (fail-safe)
        print(f"⚠️  Erro ao validar PMID {pmid}: {e} (assumindo válido)")
        return True

    except Exception as e:
        # Erro inesperado: não bloquear laudo (fail-safe)
        print(f"⚠️  Erro inesperado ao validar PMID {pmid}: {e} (assumindo válido)")
        return True


def extract_and_validate_pmids(text: str) -> Tuple[List[str], List[str]]:
    """
    Extrai todos PMIDs do texto e valida cada um contra PubMed.

    Args:
        text: Texto do laudo contendo PMIDs (ex: "Estudo (PMID: 12345678) demonstra...")

    Returns:
        Tupla (pmids_validos, pmids_invalidos)

    Exemplos:
        >>> extract_and_validate_pmids("Estudo PMID: 38169319 e PMID: 99999999")
        (['38169319'], ['99999999'])

        >>> extract_and_validate_pmids("Sem PMIDs neste texto")
        ([], [])

    Padrões reconhecidos:
        - "PMID: 12345678"
        - "PMID:12345678"
        - "pmid: 12345678" (case-insensitive)
    """
    # Extrair todos PMIDs do texto
    # Padrão: "PMID:" seguido de 8 dígitos (case-insensitive)
    pmids_encontrados = re.findall(r'PMID:\s*(\d{8})', text, re.IGNORECASE)

    # Remover duplicatas (preservar ordem)
    pmids_unicos = list(dict.fromkeys(pmids_encontrados))

    # Validar cada PMID
    pmids_validos = []
    pmids_invalidos = []

    for pmid in pmids_unicos:
        if validate_pmid(pmid):
            pmids_validos.append(pmid)
        else:
            pmids_invalidos.append(pmid)

    return pmids_validos, pmids_invalidos


def get_pmid_validation_report(text: str) -> dict:
    """
    Gera relatório completo de validação de PMIDs para uso no QualityControlAgent.

    Args:
        text: Texto do laudo

    Returns:
        Dicionário com estatísticas de validação

    Exemplo:
        {
            "total_pmids": 3,
            "pmids_validos": ["38169319", "36719670"],
            "pmids_invalidos": ["99999999"],
            "taxa_validacao": 66.67,
            "status": "ATENÇÃO"  # "OK", "ATENÇÃO", "ERRO"
        }
    """
    pmids_validos, pmids_invalidos = extract_and_validate_pmids(text)

    total = len(pmids_validos) + len(pmids_invalidos)
    taxa = (len(pmids_validos) / total * 100) if total > 0 else 100.0

    # Determinar status
    if total == 0:
        status = "OK"  # Sem PMIDs = não há problema
    elif len(pmids_invalidos) == 0:
        status = "OK"  # Todos válidos
    elif len(pmids_invalidos) < len(pmids_validos):
        status = "ATENÇÃO"  # Maioria válidos, alguns inválidos
    else:
        status = "ERRO"  # Maioria inválidos

    return {
        "total_pmids": total,
        "pmids_validos": pmids_validos,
        "pmids_invalidos": pmids_invalidos,
        "taxa_validacao": round(taxa, 2),
        "status": status
    }
