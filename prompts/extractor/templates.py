"""Templates de prompts para o ClaudeExtractor."""

from __future__ import annotations

from typing import Any, Iterable


CATEGORY_ORDER: list[str] = [
    "questionario",
    "inss",
    "exames",
    "relatorio_medico",
]

CATEGORY_GUIDANCE: dict[str, str] = {
    "questionario": (
        "Priorize dados de identificação: nome completo, CPF, sexo, profissão, idade e data do acidente. "
        "Use apenas respostas explícitas do questionário; se um campo não existir aqui, retorne null."
    ),
    "inss": (
        "Foque em laudos e relatórios do INSS: códigos CID, descrição do diagnóstico, cronologia de benefícios e vínculos profissionais. "
        "Utilize a terminologia oficial quando disponível."
    ),
    "exames": (
        "Extraia achados objetivos de exames de imagem ou laboratoriais (tipo, data, resultado). Liste cada exame encontrado."
    ),
    "relatorio_medico": (
        "Capture conclusões, recomendações e documentos médicos assinados (atestado, relatório, parecer)."
    ),
}

DEFAULT_CATEGORY_GUIDANCE = "Extraia apenas informações diretamente presentes nesta seção."

FULL_DOCUMENT_FOCUS = (
    "Analise o documento médico-legal completo fornecido abaixo e extraia APENAS informações explicitamente presentes no texto. "
    "NÃO invente ou suponha dados que não estejam claramente escritos."
)

JSON_RESPONSE_TEMPLATE = """Retorne um JSON estruturado com esta EXATA estrutura (sem texto adicional, apenas JSON válido):

{
  "identificacao": {
    "nome": "Nome completo do paciente ou null",
    "cpf": "CPF formatado ou null",
    "idade_atual": número ou null,
    "idade_epoca_acidente": número ou null,
    "profissao": "Profissão exata ou null",
    "sexo": "M/F ou null",
    "data_nascimento": "DD/MM/AAAA ou null"
  },
  "acidente": {
    "data": "DD/MM/AAAA ou null",
    "tipo": "Descrição curta do tipo de acidente ou null",
    "local": "Local onde ocorreu ou null",
    "circunstancias": "Circunstâncias resumidas ou null",
    "boletim_ocorrencia": "Número do BO ou null"
  },
  "diagnostico": {
    "cid_principal": "CID principal ou null",
    "cid_secundarios": ["lista de CIDs secundários"],
    "descricao_diagnostico": "Descrição resumida ou null",
    "diagnosticos_texto": ["lista de diagnósticos descritos sem CID"],
    "sequelas": ["lista de sequelas mencionadas"]
  },
  "cronologia": [
    {
      "data": "DD/MM/AAAA",
      "evento": "Descrição objetiva do evento médico",
      "fonte": "Documento/página de onde foi extraído ou null"
    }
  ],
  "tratamentos": ["lista de tratamentos realizados"],
  "exames_complementares": [
    {
      "tipo": "Tipo do exame",
      "data": "DD/MM/AAAA ou null",
      "resultado": "Resultado resumido"
    }
  ],
  "limitacoes_funcionais": ["lista de limitações funcionais descritas"],
  "contexto_profissional": "Descrição do contexto de trabalho ou null",
  "documentos_medicos": [
    {
      "tipo": "Tipo do documento (Laudo RX, Relatório médico, etc)",
      "data": "DD/MM/AAAA ou null",
      "profissional": "Nome do médico ou null",
      "instituicao": "Nome da instituição ou null",
      "conteudo_resumido": "Principais achados/conclusões"
    }
  ]
}"""


def _collect_top_cids(cid_validator: Any, sample_codes: Iterable[str] | None = None, limit: int = 5) -> list[str]:
    if not cid_validator:
        return []

    codes = sample_codes or ["M51", "M17", "M54.4", "M75.1", "S72", "S82", "T93", "G56.0"]
    collected: list[str] = []

    for code in codes:
        if not hasattr(cid_validator, "is_valid"):
            break
        try:
            is_valid = cid_validator.is_valid(code)
        except Exception:  # pragma: no cover - defensivo
            is_valid = False

        if not is_valid:
            continue

        try:
            info = cid_validator.get_info(code)
        except Exception:  # pragma: no cover - defensivo
            info = None

        if isinstance(info, dict) and "descricao" in info:
            collected.append(f"- {code}: {info['descricao']}")
        else:
            collected.append(f"- {code}")

        if len(collected) >= limit:
            break

    return collected


def build_rules_block(cid_validator: Any | None = None, *, include_cids: bool = True) -> str:
    """
    Constrói o bloco de regras para o prompt.

    Args:
        cid_validator: Instância do validador de CID (opcional).
        include_cids: Flag para controlar a inclusão da lista de CIDs (NOVO).
                      Usado pelo Passo 1 de Identificação para suprimir CIDs.
    """
    base_rules = """REGRAS CRÍTICAS:
1. Nome do paciente: extrair APENAS o nome completo explícito (geralmente no cabeçalho)
2. Sexo/Gênero: buscar por "sexo", "gênero", "masc/fem", "M/F", pronomes e nomes (ex.: Sr./Sra.)
3. Profissão: procurar termos como "profissão", "ocupação", "trabalha como"
4. Datas: converter para formato DD/MM/AAAA quando possível
5. Cronologia: eventos devem ter data + descrição objetiva
6. CPF: manter formatação original
7. CID: buscar por "CID" ou códigos alfanuméricos (ex.: M51, S72). Se não houver, liste diagnósticos textuais
8. Documentos médicos: identifique laudos, relatórios, atestados e prontuários oficiais
9. Se um dado não estiver presente nesta seção, retorne null
10. Ao encontrar datas explícitas (ex.: "Início da Doença", "Data do Exame", "Data do Evento"), copie-as integralmente; quando ausentes, devolva null em vez de frases como "data não especificada".
11. Relacione todos os procedimentos terapêuticos descritos (infiltrações, bloqueios, pilates, fisioterapia, medicações). Se não houver detalhe, retorne null.
"""

    # Se a flag include_cids for Falsa (como no Passo 1 de ID), retorna apenas as regras base.
    if not include_cids:
        return base_rules

    cid_lines = _collect_top_cids(cid_validator)
    if cid_lines:
        base_rules += "\nCIDs MAIS COMUNS EM PERÍCIAS (para referência):\n" + "\n".join(cid_lines)

    return base_rules


def build_full_document_focus() -> str:
    return FULL_DOCUMENT_FOCUS


def build_category_focus(category: str, pages_info: str) -> str:
    normalized = (category or "geral").lower()
    if normalized == "geral":
        return FULL_DOCUMENT_FOCUS

    guidance = CATEGORY_GUIDANCE.get(normalized, DEFAULT_CATEGORY_GUIDANCE)
    return (
        f"Você está analisando a seção '{normalized}' do documento (páginas {pages_info}). "
        f"{guidance} Use exclusivamente estes trechos; se um dado não estiver aqui, devolva null."
    )


__all__ = [
    "CATEGORY_ORDER",
    "CATEGORY_GUIDANCE",
    "DEFAULT_CATEGORY_GUIDANCE",
    "JSON_RESPONSE_TEMPLATE",
    "build_rules_block",
    "build_full_document_focus",
    "build_category_focus",
]