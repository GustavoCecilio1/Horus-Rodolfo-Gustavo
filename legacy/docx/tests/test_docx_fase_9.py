"""
Testes TDD para Fase 9: Referências Bibliográficas

FASE 9: Formatação de Referências Bibliográficas (ABNT/Vancouver)
- Seção: "8. REFERÊNCIAS BIBLIOGRÁFICAS"
- Lista numerada (1-N)
- Hanging indent (0.5")
- Títulos de obras em itálico
- Espaçamento 10pt entre referências

Cobertura:
- Detecção da seção de referências
- Extração de referências numeradas
- Formatação com hanging indent
- Aplicação de itálico em títulos
- Parsing de elementos bibliográficos (autores, anos, títulos)

Autor: Sistema Hórus V3.4
Data: 27/10/2025
"""

import pytest
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

from utils.docx_formatter import LaudoDocxFormatter


# ==================== FASE 9.1: DETECÇÃO DA SEÇÃO ====================

def test_fase9_detecta_referencias():
    """
    FASE 9.1.1: Detecta seção "8. REFERÊNCIAS BIBLIOGRÁFICAS"

    Pensamento Pericial:
    - Última seção do laudo (após Conclusão)
    - Título sempre em maiúsculas
    - Numeração 8 (após 7. CONCLUSÃO)
    """
    laudo_text = """
7. CONCLUSÃO

Após análise detalhada...

8. REFERÊNCIAS BIBLIOGRÁFICAS

1. BRASIL. Decreto nº 3.048, de 6 de maio de 1999.
2. BRASIL. Lei nº 8.213, de 24 de julho de 1991.
"""

    formatter = LaudoDocxFormatter()
    refs_text = formatter._extract_section_referencias(laudo_text)

    assert refs_text != "", "Deve detectar seção de referências"
    assert "BRASIL. Decreto" in refs_text
    assert "Lei nº 8.213" in refs_text


def test_fase9_titulo_referencias():
    """
    FASE 9.1.2: Valida formato do título da seção

    Pensamento Dev:
    - Suportar variações: "REFERÊNCIAS" / "REFERENCIAS"
    - Captura até EOF (última seção)
    """
    laudo_text = """
8. REFERENCIAS BIBLIOGRÁFICAS

1. Moore, K. L. (2018). Clinically Oriented Anatomy.
"""

    formatter = LaudoDocxFormatter()
    refs_text = formatter._extract_section_referencias(laudo_text)

    assert refs_text != "", "Deve detectar variação sem acento"
    assert "Moore" in refs_text


def test_fase9_detecta_inicio_fim():
    """
    FASE 9.1.3: Detecta início e fim corretos da seção

    Pensamento Dev:
    - Início: após "8. REFERÊNCIAS"
    - Fim: EOF (não há seção 9)
    - NÃO capturar título
    """
    laudo_text = """
7. CONCLUSÃO

Texto da conclusão.

8. REFERÊNCIAS BIBLIOGRÁFICAS

1. BRASIL. Lei nº 8.213/91.
2. Moore, K. L. (2018). Anatomia.

Dr. Fulano
CRM 12345
"""

    formatter = LaudoDocxFormatter()
    refs_text = formatter._extract_section_referencias(laudo_text)

    # NÃO deve capturar título da seção
    assert "8. REFERÊNCIAS BIBLIOGRÁFICAS" not in refs_text

    # DEVE capturar referências
    assert "BRASIL. Lei" in refs_text
    assert "Moore, K. L." in refs_text

    # PODE capturar assinatura (última seção do documento)
    # Mas idealmente deve parar antes


# ==================== FASE 9.2: FORMATAÇÃO DA LISTA ====================

def test_fase9_numeracao_sequencial():
    """
    FASE 9.2.1: Formata lista com numeração 1-N

    Pensamento Pericial:
    - Numeração sequencial facilita citação no texto
    - Padrão ABNT: lista numerada
    """
    laudo_text = """
8. REFERÊNCIAS BIBLIOGRÁFICAS

1. BRASIL. Decreto nº 3.048/99.
2. BRASIL. Lei nº 8.213/91.
3. Moore, K. L. (2018). Anatomia.
"""

    formatter = LaudoDocxFormatter()
    output_path = Path("test_output_fase9_numeracao.docx")

    # Criar documento mínimo
    formatter._format_patient_identification({'nome': 'Teste', 'cpf': '000.000.000-00'})

    refs_text = formatter._extract_section_referencias(laudo_text)
    formatter._format_referencias_section(refs_text)

    formatter.doc.save(output_path)

    # Validar
    doc = Document(output_path)

    # Encontrar referências no documento
    refs_found = []
    for para in doc.paragraphs:
        texto = para.text.strip()
        if texto.startswith(('1.', '2.', '3.')):
            refs_found.append(texto)

    assert len(refs_found) == 3, f"Deve ter 3 referências, encontrou {len(refs_found)}"
    assert refs_found[0].startswith("1."), "Primeira referência deve começar com '1.'"
    assert refs_found[1].startswith("2."), "Segunda referência deve começar com '2.'"
    assert refs_found[2].startswith("3."), "Terceira referência deve começar com '3.'"

    # Cleanup
    output_path.unlink()


def test_fase9_hanging_indent():
    """
    FASE 9.2.2: Aplica hanging indent (0.5") nas referências

    Pensamento Pericial:
    - Hanging indent = primeira linha normal, resto indentado
    - Facilita localização visual do número
    - Padrão ABNT/APA
    """
    laudo_text = """
8. REFERÊNCIAS BIBLIOGRÁFICAS

1. BRASIL. Decreto nº 3.048, de 6 de maio de 1999. Aprova o Regulamento da Previdência Social, e dá outras providências.
2. Moore, K. L., Dalley, A. F., & Agur, A. M. R. (2018). Clinically Oriented Anatomy. 8th Edition. Lippincott Williams & Wilkins.
"""

    formatter = LaudoDocxFormatter()
    output_path = Path("test_output_fase9_hanging.docx")

    formatter._format_patient_identification({'nome': 'Teste', 'cpf': '000.000.000-00'})

    refs_text = formatter._extract_section_referencias(laudo_text)
    formatter._format_referencias_section(refs_text)

    formatter.doc.save(output_path)

    # Validar
    doc = Document(output_path)

    # Encontrar parágrafos de referências
    ref_paragraphs = []
    for para in doc.paragraphs:
        if para.text.strip().startswith(('1.', '2.')):
            ref_paragraphs.append(para)

    assert len(ref_paragraphs) >= 2, "Deve ter pelo menos 2 referências"

    for para in ref_paragraphs:
        # Hanging indent: left_indent > 0 E first_line_indent < 0
        # OU: left_indent = 0.5" e first_line_indent = -0.5"
        left_indent = para.paragraph_format.left_indent
        first_line = para.paragraph_format.first_line_indent

        # Aceitar diferentes implementações de hanging indent
        has_hanging = (
            (left_indent and left_indent > Inches(0.3)) or
            (first_line and first_line < Inches(-0.3))
        )

        assert has_hanging, f"Referência deve ter hanging indent (left={left_indent}, first={first_line})"

    # Cleanup
    output_path.unlink()


def test_fase9_titulos_italico():
    """
    FASE 9.2.3: Aplica itálico em títulos de obras

    Pensamento Pericial:
    - Títulos de livros/obras SEMPRE em itálico (padrão ABNT)
    - Facilita distinção visual
    - Exemplo: "Clinically Oriented Anatomy" → *Clinically Oriented Anatomy*
    """
    laudo_text = """
8. REFERÊNCIAS BIBLIOGRÁFICAS

1. Moore, K. L. (2018). Clinically Oriented Anatomy. 8th Edition. Lippincott.
2. Canale, S. T. (2020). Campbell's Operative Orthopaedics. 14th Edition. Elsevier.
3. Organização Mundial da Saúde. CIF: Classificação Internacional de Funcionalidade. EDUSP; 2020.
"""

    formatter = LaudoDocxFormatter()
    output_path = Path("test_output_fase9_italico.docx")

    formatter._format_patient_identification({'nome': 'Teste', 'cpf': '000.000.000-00'})

    refs_text = formatter._extract_section_referencias(laudo_text)
    formatter._format_referencias_section(refs_text)

    formatter.doc.save(output_path)

    # Validar
    doc = Document(output_path)

    # Procurar runs em itálico nas referências
    italic_texts = []
    for para in doc.paragraphs:
        for run in para.runs:
            if run.font.italic:
                italic_texts.append(run.text)

    # Deve ter pelo menos 1 título em itálico
    assert len(italic_texts) > 0, "Deve ter pelo menos 1 título em itálico"

    # Validar que títulos esperados estão em itálico
    all_italic_text = " ".join(italic_texts)

    # Pelo menos um dos títulos deve estar em itálico
    has_title_italic = (
        "Clinically Oriented Anatomy" in all_italic_text or
        "Campbell's Operative Orthopaedics" in all_italic_text or
        "CIF" in all_italic_text or
        "Classificação Internacional" in all_italic_text
    )

    assert has_title_italic, f"Pelo menos um título deve estar em itálico. Encontrado: {italic_texts}"

    # Cleanup
    output_path.unlink()


# ==================== FASE 9.3: PARSING BIBLIOGRÁFICO ====================

def test_fase9_detecta_autores():
    """
    FASE 9.3.1: Detecta autores em referências

    Pensamento Dev:
    - Padrões: "BRASIL.", "Sobrenome, Iniciais.", "Organização"
    - Até primeiro ponto ou parênteses
    """
    refs_text = """
1. BRASIL. Decreto nº 3.048/99.
2. Moore, K. L., Dalley, A. F. (2018). Anatomia.
3. Organização Mundial da Saúde. CIF: Classificação.
"""

    formatter = LaudoDocxFormatter()
    referencias = formatter._extract_referencias_numeradas(refs_text)

    assert len(referencias) == 3, f"Deve extrair 3 referências, extraiu {len(referencias)}"

    # Validar conteúdo
    assert "BRASIL" in referencias[0]
    assert "Moore" in referencias[1]
    assert "Organização" in referencias[2] or "OMS" in referencias[2]


def test_fase9_detecta_anos():
    """
    FASE 9.3.2: Detecta anos (YYYY) em referências

    Pensamento Dev:
    - Regex: \\(\\d{4}\\) ou \\d{4}
    - Validar range: 1900-2099
    """
    refs_text = """
1. BRASIL. Decreto nº 3.048, de 6 de maio de 1999.
2. Moore, K. L. (2018). Clinically Oriented Anatomy.
3. Canale, S. T., & Beaty, J. H. (2020). Campbell's Operative Orthopaedics.
"""

    formatter = LaudoDocxFormatter()
    referencias = formatter._extract_referencias_numeradas(refs_text)

    assert len(referencias) == 3

    # Validar presença de anos
    assert "1999" in referencias[0]
    assert "2018" in referencias[1]
    assert "2020" in referencias[2]


def test_fase9_detecta_titulos_obras():
    """
    FASE 9.3.3: Detecta títulos de obras em referências

    Pensamento Dev:
    - Títulos após ano (entre parênteses)
    - Até ponto final ou "Edition"
    - Capitalização: Title Case ou ALL CAPS (para legislação)
    """
    refs_text = """
1. BRASIL. Lei nº 8.213, de 24 de julho de 1991. Dispõe sobre os Planos de Benefícios da Previdência Social.
2. Moore, K. L. (2018). Clinically Oriented Anatomy. 8th Edition.
3. Organização Mundial da Saúde. CIF: Classificação Internacional de Funcionalidade, Incapacidade e Saúde. São Paulo: EDUSP; 2020.
"""

    formatter = LaudoDocxFormatter()
    titulos = formatter._detect_titulos_italico(refs_text)

    # Deve detectar pelo menos 2 títulos de obras (não legislação)
    assert len(titulos) >= 2, f"Deve detectar pelo menos 2 títulos, detectou {len(titulos)}"

    # Validar que títulos esperados foram detectados
    all_titulos = " ".join(titulos)

    # Pelo menos um título científico deve ser detectado
    has_scientific_title = (
        "Clinically Oriented Anatomy" in all_titulos or
        "CIF" in all_titulos or
        "Classificação" in all_titulos
    )

    assert has_scientific_title, f"Deve detectar título científico. Detectados: {titulos}"


# ==================== FASE 9.4: TESTE DE INTEGRAÇÃO ====================

def test_integracao_fase9_completa():
    """
    FASE 9.4: Teste de integração completa da Fase 9

    Valida:
    - Detecção da seção
    - Extração de referências
    - Formatação com hanging indent
    - Aplicação de itálico
    - Estrutura completa do documento
    """
    laudo_text = """
LAUDO MÉDICO PERICIAL

● INTERESSADO: TESTE FASE 9
● CPF: 000.000.000-00

7. CONCLUSÃO

Após análise detalhada, conclui-se que o periciando apresenta sequelas permanentes.

8. REFERÊNCIAS BIBLIOGRÁFICAS

1. BRASIL. Decreto nº 3.048, de 6 de maio de 1999. Aprova o Regulamento da Previdência Social, e dá outras providências.
2. BRASIL. Lei nº 8.213, de 24 de julho de 1991. Dispõe sobre os Planos de Benefícios da Previdência Social e dá outras providências.
3. Moore, K. L., Dalley, A. F., & Agur, A. M. R. (2018). Clinically Oriented Anatomy. 8th Edition. Lippincott Williams & Wilkins.
4. Canale, S. T., & Beaty, J. H. (2020). Campbell's Operative Orthopaedics. 14th Edition. Elsevier.

Dr. Perito Médico
CRM 12345
"""

    formatter = LaudoDocxFormatter()
    output_path = Path("test_output_fase9_integracao.docx")

    # Criar documento completo
    patient_info = {'nome': 'TESTE FASE 9', 'cpf': '000.000.000-00'}
    formatter._format_patient_identification(patient_info)

    # Adicionar conclusão
    conclusao_text = "Após análise detalhada, conclui-se que o periciando apresenta sequelas permanentes."
    formatter._format_conclusao_section(conclusao_text)

    # Adicionar referências (FASE 9)
    refs_text = formatter._extract_section_referencias(laudo_text)
    formatter._format_referencias_section(refs_text)

    # Aplicar fonte global
    formatter._apply_font_globally()

    formatter.doc.save(output_path)

    # Validar documento
    doc = Document(output_path)

    # 1. Validar presença do título "REFERÊNCIAS BIBLIOGRÁFICAS"
    titulos = [p.text for p in doc.paragraphs if "REFERÊNCIAS" in p.text.upper()]
    assert len(titulos) > 0, "Deve ter título da seção de referências"

    # 2. Validar presença de 4 referências numeradas
    refs_encontradas = [p for p in doc.paragraphs if p.text.strip().startswith(('1.', '2.', '3.', '4.'))]
    assert len(refs_encontradas) >= 4, f"Deve ter 4 referências, encontrou {len(refs_encontradas)}"

    # 3. Validar hanging indent
    for ref_para in refs_encontradas:
        left_indent = ref_para.paragraph_format.left_indent
        first_line = ref_para.paragraph_format.first_line_indent

        has_indent = (left_indent and left_indent > Inches(0.3)) or (first_line and first_line < Inches(-0.3))
        assert has_indent, "Referências devem ter hanging indent"

    # 4. Validar itálico em títulos
    italic_count = sum(1 for p in doc.paragraphs for run in p.runs if run.font.italic)
    assert italic_count > 0, "Deve ter pelo menos 1 título em itálico"

    # 5. Validar espaçamento entre referências (10pt)
    for ref_para in refs_encontradas[:3]:  # Primeiras 3
        space_after = ref_para.paragraph_format.space_after
        assert space_after and space_after >= Pt(8), "Deve ter espaçamento mínimo de 8pt entre referências"

    # Cleanup
    output_path.unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
