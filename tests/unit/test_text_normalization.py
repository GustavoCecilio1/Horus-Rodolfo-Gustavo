from utils.gender_helper import normalize_sentence_case


def test_normalize_sentence_case_lowercases_mid_sentence():
    texto = "Região da mão fica dormente, Não pode pegar peso e Falta mobilidade."
    resultado = normalize_sentence_case(texto)
    esperado = "Região da mão fica dormente, não pode pegar peso e falta mobilidade."
    assert resultado == esperado


def test_normalize_sentence_case_preserves_acronyms():
    texto = "Documentos apresentados: CID S92, CRM 1234, CPF 000."
    resultado = normalize_sentence_case(texto)
    assert "CID" in resultado
    assert "CRM" in resultado
    assert "CPF" in resultado


def test_normalize_sentence_case_keeps_proper_names():
    texto = "Foi atendido no Hospital São Lucas e Dr. Manoel Cardoso."
    resultado = normalize_sentence_case(texto)
    assert "Hospital São Lucas" in resultado
    assert "Dr. Manoel Cardoso" in resultado


def test_normalize_sentence_case_multiple_sentences():
    texto = "Paciente relata Dor crônica. Atualmente, Realiza fisioterapia semanal."
    resultado = normalize_sentence_case(texto)
    esperado = "Paciente relata dor crônica. Atualmente, realiza fisioterapia semanal."
    assert resultado == esperado


def test_normalize_sentence_case_handles_inverted_caps():
    texto = "pERDEU o controle da moto e CAIU sobre o braço."
    resultado = normalize_sentence_case(texto)
    esperado = "Perdeu o controle da moto e caiu sobre o braço."
    assert resultado == esperado

