from types import SimpleNamespace

import pytest

from prompts.extractor import templates


class DummyValidator:
    def __init__(self, valid_codes):
        self.valid_codes = set(valid_codes)

    def is_valid(self, code):
        return code in self.valid_codes

    def get_info(self, code):
        if code not in self.valid_codes:
            raise ValueError("Código inválido")
        return {"descricao": f"Descricao {code}"}


def test_build_rules_block_includes_top_cids():
    validator = DummyValidator({"M51"})

    rules = templates.build_rules_block(validator)

    assert "REGRAS CRÍTICAS" in rules
    assert "- M51: Descricao M51" in rules


def test_build_rules_block_without_validator():
    rules = templates.build_rules_block(None)

    assert "CIDs MAIS COMUNS" not in rules


@pytest.mark.parametrize(
    "category,pages,expected_substring",
    [
        ("questionario", "1,2", "dados de identificação"),
        ("inss", "5", "laudos e relatórios do INSS"),
        ("exames", "10", "exames de imagem"),
    ],
)
def test_build_category_focus_known_categories(category, pages, expected_substring):
    focus = templates.build_category_focus(category, pages)

    assert category in focus
    assert pages in focus
    assert expected_substring in focus


def test_build_category_focus_unknown_category_uses_default():
    focus = templates.build_category_focus("outros", "X")

    assert "outros" in focus
    assert templates.DEFAULT_CATEGORY_GUIDANCE in focus


def test_build_full_document_focus_uses_constant():
    assert templates.build_full_document_focus() == templates.FULL_DOCUMENT_FOCUS


def test_category_order_is_exposed():
    assert templates.CATEGORY_ORDER == [
        "questionario",
        "inss",
        "exames",
        "relatorio_medico",
    ]

