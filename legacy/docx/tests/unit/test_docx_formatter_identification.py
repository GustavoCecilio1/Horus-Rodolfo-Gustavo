from utils.docx_formatter import LaudoDocxFormatter


def test_identification_section_does_not_insert_title_heading():
    formatter = LaudoDocxFormatter()

    formatter._format_patient_identification(  # pylint: disable=protected-access
        {'nome': 'Fulano de Tal', 'cpf': '01234567890'},
        include_heading=False,
    )

    non_empty = [p.text for p in formatter.doc.paragraphs if p.text.strip()]
    assert non_empty
    assert non_empty[0].startswith('● INTERESSADO')
    assert 'LAUDO MÉDICO PERICIAL' not in non_empty[0]


