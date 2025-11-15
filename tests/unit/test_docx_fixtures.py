import importlib


def test_docx_samples_module_provides_sample_text():
    samples = importlib.import_module('tests.fixtures.docx_samples')

    assert hasattr(samples, 'SAMPLE_LAUDO_TEXT')
    texto = samples.SAMPLE_LAUDO_TEXT
    assert isinstance(texto, str)
    assert 'PARECER TÉCNICO' in texto.upper()


def test_docx_samples_module_provides_sample_metadata():
    samples = importlib.import_module('tests.fixtures.docx_samples')

    assert hasattr(samples, 'SAMPLE_PATIENT_INFO')
    metadata = samples.SAMPLE_PATIENT_INFO
    assert set(metadata.keys()) >= {'nome', 'cpf', 'processo'}


def test_docx_samples_module_provides_sample_references():
    samples = importlib.import_module('tests.fixtures.docx_samples')

    assert hasattr(samples, 'SAMPLE_REFERENCIAS')
    referencias = samples.SAMPLE_REFERENCIAS
    assert isinstance(referencias, list)
    assert len(referencias) >= 1



