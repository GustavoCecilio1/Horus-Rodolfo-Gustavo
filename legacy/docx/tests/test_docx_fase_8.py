"""
TESTES TDD - FASE 8 - DOCX FORMATTER V2.0

Fase 8: Conclusão (3 parágrafos estruturados)

Data: 27/10/2025 17:45
Responsável: Claude Haiku 4.5 (SWE + Perito Médico)

═══════════════════════════════════════════════════════════════════════════════
PROTOCOLO TDD OBRIGATÓRIO:
1. ✅ Testes ESCRITOS PRIMEIRO (RED - devem falhar)
2. ⏳ Código implementado (GREEN)
3. 🔄 Refatoração (REFACTOR)
═══════════════════════════════════════════════════════════════════════════════

PADRÃO CONCLUSÃO (baseado em análise de 3 laudos):

Parágrafo 1 (25-45 palavras):
"Após análise detalhada da documentação apresentada, conclui-se que [Sr./Sra.]
[NOME] apresenta sequelas permanentes em [LOCAL LESÃO], decorrentes de
[TIPO ACIDENTE] ocorrido em [DATA/TEMPORAL]."

Parágrafo 2 (35-55 palavras):
"Estas sequelas caracterizam-se por [LISTA CARACTERÍSTICAS]. Tais alterações
implicam em redução [consolidada/substancial] da sua capacidade laborativa para
a atividade habitual de [PROFISSÃO]."

Parágrafo 3 (35-65 palavras - OBRIGATÓRIO LEGAL):
"O quadro clínico apresentado enquadra-se nos critérios legais para a concessão
de auxílio-acidente, conforme preconizado pelo art. 86 da Lei 8.213/91 e pelo
Anexo III do Decreto 3.048/99, uma vez que há sequela definitiva..."
"""

import pytest
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from utils.docx_formatter import LaudoDocxFormatter


# ═══════════════════════════════════════════════════════════════════════════════
# FASE 8: CONCLUSÃO (3 PARÁGRAFOS ESTRUTURADOS)
# ═══════════════════════════════════════════════════════════════════════════════

class TestFase8Conclusao:
    """
    FASE 8: Conclusão em 3 parágrafos estruturados.

    Contexto Pericial:
    - Parágrafo 1 (25-45 palavras): Apresentação de sequelas
    - Parágrafo 2 (35-55 palavras): Características + redução capacidade laboral
    - Parágrafo 3 (35-65 palavras): Encaixe legal (Lei 8.213/91 art. 86 + Decreto 3.048/99)

    Requisitos Legais:
    - OBRIGATÓRIO: Lei 8.213/91 art. 86
    - OBRIGATÓRIO: Decreto 3.048/99 Anexo III
    - Busca flexível (8213, Lei, Decreto, 3048 em qualquer ordem)
    - Tolerância word count: ±5 palavras

    Dinâmica de Gênero:
    - Sr./Sra. extraído do nome do paciente
    - Periciando/pericianda ajustado dinamicamente
    - Trabalhador/trabalhadora conforme gênero
    """

    @pytest.fixture
    def formatter(self):
        """Cria instância do formatter para testes."""
        return LaudoDocxFormatter()

    @pytest.fixture
    def conclusao_sample_antonio(self):
        """
        Sample de conclusão baseada no caso ANTONIO LIMA (masculino).
        Fonte: /Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/data/input/doc_laudos/LAUDO - ANTONIO LIMA DE SOUSA.pdf
        """
        return """
        6. CONCLUSÃO

        Após análise detalhada da documentação apresentada, conclui-se que Sr. Antonio Lima
        apresenta sequelas permanentes em membro inferior esquerdo, decorrentes de acidente
        com arma de fogo ocorrido em 2002.

        Estas sequelas caracterizam-se por lesão do tendão de Aquiles, paralisia de fibular,
        deformidade equino-varo de pé esquerdo, hipotrofia muscular e força muscular grau 0/5
        para dorsiflexores. Tais alterações implicam em redução consolidada da sua capacidade
        laborativa para a atividade habitual de lavrador.

        O quadro clínico apresentado enquadra-se nos critérios legais para a concessão de
        auxílio-acidente, conforme preconizado pelo art. 86 da Lei 8.213/91 e pelo Anexo III
        do Decreto 3.048/99, uma vez que há sequela definitiva de acidente com lesão neurológica
        periférica e deformidade articular fixa, determinando incapacidade permanente para o
        trabalho anterior.
        """

    @pytest.fixture
    def conclusao_sample_josefa(self):
        """
        Sample de conclusão baseada no caso JOSEFA (feminino).
        Fonte: /Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/data/input/doc_laudos/LAUDO - JOSEFA .pdf
        """
        return """
        6. CONCLUSÃO

        Após análise detalhada da documentação apresentada, conclui-se que Sra. Josefa
        apresenta sequelas permanentes em pelvis e membros inferiores, decorrentes de
        acidente veicular ocorrido em 2023.

        Estas sequelas caracterizam-se por fraturas de pelvis e fêmur com limitação de
        amplitude articular, dor residual e marcha antálgica. Tais alterações implicam em
        redução substancial da sua capacidade laborativa para a atividade habitual de
        trabalhadora rural.

        O quadro clínico apresentado enquadra-se nos critérios legais para a concessão de
        auxílio-acidente, conforme preconizado pelo art. 86 da Lei 8.213/91 e pelo Anexo III
        do Decreto 3.048/99, uma vez que há sequela consolidada de múltiplo trauma com
        comprometimento funcional permanente, determinando incapacidade para o trabalho anterior.
        """

    @pytest.fixture
    def conclusao_sample_claudeci(self):
        """
        Sample de conclusão baseada no caso CLAUDECI (masculino).
        Fonte: /Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/data/input/doc_laudos/LAUDO - CLAUDECI.pdf
        """
        return """
        6. CONCLUSÃO

        Após análise detalhada da documentação apresentada, conclui-se que Sr. Claudeci
        apresenta sequelas permanentes em membro inferior esquerdo, decorrentes de acidente
        de trabalho ocorrido em agosto de 2023.

        Estas sequelas caracterizam-se por lesão complexa com atrofia muscular, deformidade
        residual e limitação funcional importante. Tais alterações implicam em redução
        consolidada da sua capacidade laborativa para a atividade habitual de trabalhador rural.

        O quadro clínico apresentado enquadra-se nos critérios legais para a concessão de
        auxílio-acidente, conforme preconizado pelo art. 86 da Lei 8.213/91 e pelo Anexo III
        do Decreto 3.048/99, uma vez que há sequela permanente de acidente ocupacional com
        comprometimento funcional consolidado, determinando incapacidade permanente para o
        trabalho anterior.
        """

    # ──────────────────────────────────────────────────────────────────────────────
    # 🔴 TESTES RED PHASE - Devem FALHAR Inicialmente
    # ──────────────────────────────────────────────────────────────────────────────

    def test_fase8_detecta_secao_conclusao(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.1: Detectar seção "6. CONCLUSÃO"

        RED: Função _extract_section_conclusao() não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        assert secao is not None
        assert len(secao) > 0
        assert "Após análise detalhada" in secao

    def test_fase8_extrai_3_paragrafos(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.2: Conclusão sempre contém EXATAMENTE 3 parágrafos

        RED: Método _extract_paragrafos_conclusao() não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        assert len(paragrafos) == 3, f"Esperado 3 parágrafos, obteve {len(paragrafos)}"

        # Validar que cada parágrafo tem conteúdo
        for i, para in enumerate(paragrafos):
            assert "texto" in para or isinstance(para, dict), f"Parágrafo {i} não é dict com 'texto'"
            assert len(para.get("texto", "")) > 0, f"Parágrafo {i} está vazio"

    def test_fase8_paragrafo1_word_count(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.3: Parágrafo 1 tem 25-45 palavras (tolerância ±5)

        RED: Validação de word count não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        para1_texto = paragrafos[0].get("texto", "")
        palavra_count = len(para1_texto.split())

        # Tolerância: 30-40 ± 5 = 25-45
        assert 25 <= palavra_count <= 45, f"P1 tem {palavra_count} palavras, esperado 25-45"

    def test_fase8_paragrafo2_word_count(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.4: Parágrafo 2 tem 35-55 palavras (tolerância ±5)

        RED: Validação de word count não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        para2_texto = paragrafos[1].get("texto", "")
        palavra_count = len(para2_texto.split())

        # Tolerância: 40-50 ± 5 = 35-55
        assert 35 <= palavra_count <= 55, f"P2 tem {palavra_count} palavras, esperado 35-55"

    def test_fase8_paragrafo3_word_count(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.5: Parágrafo 3 tem 35-65 palavras (tolerância ±5)

        RED: Validação de word count não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        para3_texto = paragrafos[2].get("texto", "")
        palavra_count = len(para3_texto.split())

        # Tolerância: 40-60 ± 5 = 35-65
        assert 35 <= palavra_count <= 65, f"P3 tem {palavra_count} palavras, esperado 35-65"

    def test_fase8_paragrafo1_inicia_corretamente(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.6: Parágrafo 1 inicia com "Após análise detalhada"

        RED: Validação de estrutura não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        para1_texto = paragrafos[0].get("texto", "").strip()
        assert para1_texto.startswith("Após análise"), f"P1 não inicia corretamente: {para1_texto[:50]}"

    def test_fase8_lei_8213_presente_paragrafo3(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.7: Parágrafo 3 contém Lei 8.213/91 (busca flexível)

        RED: Validação de referência legal não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        para3_texto = paragrafos[2].get("texto", "").lower()

        # Busca flexível: Lei OU 8213 OU Lei 8.213
        tem_lei = "lei" in para3_texto
        tem_8213 = "8213" in para3_texto or "8.213" in para3_texto

        assert tem_lei and tem_8213, f"Lei 8.213/91 não encontrada no P3"

    def test_fase8_decreto_3048_presente_paragrafo3(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.8: Parágrafo 3 contém Decreto 3.048/99 (busca flexível)

        RED: Validação de referência legal não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)
        paragrafos = formatter._extract_paragrafos_conclusao(secao)

        para3_texto = paragrafos[2].get("texto", "").lower()

        # Busca flexível: Decreto OU 3048 OU 3.048
        tem_decreto = "decreto" in para3_texto
        tem_3048 = "3048" in para3_texto or "3.048" in para3_texto

        assert tem_decreto and tem_3048, f"Decreto 3.048/99 não encontrado no P3"

    def test_fase8_dinamica_genero_masculino(self, formatter, conclusao_sample_antonio):
        """
        ✅ Teste 8.9: Conclusão de ANTONIO (M) usa "Sr." (pronome de tratamento correto)

        RED: Validação de gênero não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_antonio)

        # ANTONIO = masculino → deve usar "Sr."
        assert "Sr." in secao, "Sr. não encontrado (esperado para masculino)"
        # Validar que não usa "Sra." (feminino)
        assert "Sra." not in secao, "Sra. encontrado - deveria ser Sr. para masculino"

    def test_fase8_dinamica_genero_feminino(self, formatter, conclusao_sample_josefa):
        """
        ✅ Teste 8.10: Conclusão de JOSEFA (F) usa "Sra." (pronome de tratamento correto)

        RED: Validação de gênero não existe
        """
        secao = formatter._extract_section_conclusao(conclusao_sample_josefa)

        # JOSEFA = feminino → deve usar "Sra."
        assert "Sra." in secao, "Sra. não encontrado (esperado para feminino)"
        # Validar que não usa "Sr." (masculino)
        assert "Sr." not in secao, "Sr. encontrado - deveria ser Sra. para feminino"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
