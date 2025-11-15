from pathlib import Path

import pytest

import generate_laudo_v3


class DummyFormatter:
    called_with = None

    def format_laudo_narrativo(self, laudo_text: str, output_path: Path) -> None:
        DummyFormatter.called_with = (laudo_text, Path(output_path))


class ErrorFormatter:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("Falha ao instanciar formatter")


def test_generate_docx_if_enabled_calls_formatter(tmp_path, monkeypatch):
    docx_helper = generate_laudo_v3.generate_docx_if_enabled

    DummyFormatter.called_with = None
    txt_path = tmp_path / 'laudo.txt'
    txt_path.write_text('conteúdo de teste', encoding='utf-8')

    result = docx_helper(
        laudo_text='conteúdo de teste',
        txt_path=txt_path,
        generate_docx=True,
        formatter_cls=DummyFormatter,
    )

    assert result is not None
    assert result.name.endswith('.docx')
    assert DummyFormatter.called_with == ('conteúdo de teste', result)


def test_generate_docx_if_disabled_skips_generation(tmp_path):
    docx_helper = generate_laudo_v3.generate_docx_if_enabled

    DummyFormatter.called_with = None
    txt_path = tmp_path / 'laudo.txt'
    txt_path.write_text('conteúdo', encoding='utf-8')

    result = docx_helper(
        laudo_text='conteúdo',
        txt_path=txt_path,
        generate_docx=False,
        formatter_cls=DummyFormatter,
    )

    assert result is None
    assert DummyFormatter.called_with is None


def test_generate_docx_if_formatter_errors_returns_none(tmp_path):
    docx_helper = generate_laudo_v3.generate_docx_if_enabled

    txt_path = tmp_path / 'laudo.txt'
    txt_path.write_text('conteúdo', encoding='utf-8')

    result = docx_helper(
        laudo_text='conteúdo',
        txt_path=txt_path,
        generate_docx=True,
        formatter_cls=ErrorFormatter,
    )

    assert result is None

