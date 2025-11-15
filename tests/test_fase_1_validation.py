"""
Testes de Validação para Fase 1 - Extração e Dados Críticos
"""

import pytest
from agents.claude_extractor_agent import ClaudeExtractorAgent, MedicalData
from utils.text_sanitization import DEFAULT_PROFESSION_FALLBACK
from utils.gender_helper import (
    validate_gender_consistency,
    fix_gender_text,
    infer_gender_from_name
)


class TestCriticalFieldValidation:
    """Testa validação de campos críticos no extractor"""

    def test_no_placeholders_in_validated_data(self):
        """Testa que dados validados não contêm placeholders com []"""
        extractor = ClaudeExtractorAgent()

        # Simular dados com campos ausentes
        data = MedicalData()
        data.identificacao.nome = "JOSEFA FREITAS DOS SANTOS"
        # Deixar outros campos como None para testar validação

        # Aplicar validação
        validated_data = extractor._validate_critical_fields(data)

        # Verificar que não há placeholders
        assert "[" not in str(validated_data.acidente.data)
        assert "]" not in str(validated_data.acidente.data)
        assert validated_data.acidente.data == "data não especificada no documento"
        assert validated_data.identificacao.profissao == DEFAULT_PROFESSION_FALLBACK

    def test_gender_inference_from_name(self):
        """Testa inferência de gênero a partir do nome"""
        assert infer_gender_from_name("Josefa Freitas dos Santos") == "F"
        assert infer_gender_from_name("Antonio Lima de Sousa") == "M"
        assert infer_gender_from_name("Maria Silva") == "F"
        assert infer_gender_from_name("João Carlos") == "M"

    def test_required_name_validation(self):
        """Testa que nome é obrigatório e lança erro se ausente"""
        extractor = ClaudeExtractorAgent()
        data = MedicalData()
        # Nome ausente deve lançar erro

        with pytest.raises(ValueError, match="Nome do paciente é obrigatório"):
            extractor._validate_critical_fields(data)


class TestGenderConsistency:
    """Testa consistência de gênero em textos"""

    def test_detect_gender_errors_feminine(self):
        """Detecta erros de gênero para paciente feminina"""
        nome = "Josefa Freitas"
        sexo = "F"
        texto = "O Sra. Josefa foi avaliado e está incapacitado."

        # Deve detectar erro sem lançar exceção para erros não críticos
        try:
            is_valid, errors = validate_gender_consistency(nome, sexo, texto)
            # Se não lançou exceção, ainda assim deve ser inválido
            assert not is_valid
            assert any("'O Sra.' deve ser 'A Sra.'" in e for e in errors)
        except ValueError as e:
            # Se lançou exceção por ser crítico, está correto
            assert "'O Sra.' deve ser 'A Sra.'" in str(e)

    def test_detect_gender_errors_masculine(self):
        """Detecta erros de gênero para paciente masculino"""
        nome = "Antonio Lima"
        sexo = "M"
        texto = "A Sr. Antonio foi avaliada e está incapacitada."

        # Deve detectar erro sem lançar exceção para erros não críticos
        try:
            is_valid, errors = validate_gender_consistency(nome, sexo, texto)
            # Se não lançou exceção, ainda assim deve ser inválido
            assert not is_valid
            assert any("'A Sr.' deve ser 'O Sr.'" in e for e in errors)
        except ValueError as e:
            # Se lançou exceção por ser crítico, está correto
            assert "'A Sr.' deve ser 'O Sr.'" in str(e)

    def test_fix_gender_text_feminine(self):
        """Corrige texto para paciente feminina"""
        texto = "O Sra. Josefa foi avaliado pelo periciando."
        fixed = fix_gender_text(texto, "F")

        assert "A Sra. Josefa" in fixed
        assert "foi avaliada" in fixed
        # Texto deveria ter sido corrigido de "pelo periciando" para "pela pericianda"
        assert "periciando" not in fixed  # Não deveria ter "periciando"
        assert "pericianda" in fixed  # Deveria ter "pericianda"

    def test_fix_gender_text_masculine(self):
        """Corrige texto para paciente masculino"""
        texto = "A Sr. Antonio foi avaliada pela pericianda."
        fixed = fix_gender_text(texto, "M")

        assert "O Sr. Antonio" in fixed
        assert "foi avaliado" in fixed
        # Texto deveria ter sido corrigido de "pela pericianda" para "pelo periciando"
        assert "pericianda" not in fixed  # Não deveria ter "pericianda"
        assert "periciando" in fixed  # Deveria ter "periciando"

    def test_critical_gender_error_raises_exception(self):
        """Erros críticos de gênero devem lançar exceção"""
        nome = "Josefa"
        sexo = "F"
        texto = "O Sra. Josefa está incapacitado."

        with pytest.raises(ValueError, match="Inconsistências críticas de gênero"):
            validate_gender_consistency(nome, sexo, texto)