import importlib


def test_cover_module_exposes_add_cover_page():
    cover_module = importlib.import_module('utils.docx.cover')
    assert hasattr(cover_module, 'add_cover_page')
    assert callable(cover_module.add_cover_page)


def test_headers_footers_module_exposes_helpers():
    headers_module = importlib.import_module('utils.docx.headers_footers')
    expected_functions = [
        'add_footer_all_pages',
        'add_header_for_remaining_pages',
    ]

    for func_name in expected_functions:
        assert hasattr(headers_module, func_name)
        assert callable(getattr(headers_module, func_name))


def test_sections_module_exposes_section_helpers():
    sections_module = importlib.import_module('utils.docx.sections')
    expected_functions = [
        'format_quesitos_section',
        'format_physical_exam_section',
        'apply_section_heading_style',
    ]

    for func_name in expected_functions:
        assert hasattr(sections_module, func_name)
        assert callable(getattr(sections_module, func_name))


def test_references_module_exposes_formatting_helpers():
    references_module = importlib.import_module('utils.docx.references')
    expected_functions = [
        'detect_titles_for_italics',
        'format_references_section',
    ]

    for func_name in expected_functions:
        assert hasattr(references_module, func_name)
        assert callable(getattr(references_module, func_name))


