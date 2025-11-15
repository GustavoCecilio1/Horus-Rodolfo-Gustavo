"""Fixtures reutilizáveis para testes de formatação DOCX."""

SAMPLE_LAUDO_TEXT = (
    "PARECER TÉCNICO MÉDICO\n\n"
    "SUMÁRIO EXECUTIVO\n"
    "Identificação do Periciando: Francisca Pereira de Sousa\n"
    "Síntese do Caso: Acidente de trabalho com sequelas em membro inferior."
)

SAMPLE_PATIENT_INFO = {
    "nome": "Francisca Pereira de Sousa",
    "cpf": "000.000.000-00",
    "processo": "0000000-00.2025.8.26.0000",
}

SAMPLE_REFERENCIAS = [
    "BRASIL. Decreto nº 3.048, de 6 de maio de 1999.",
    "Pardini, A. G.; Guedes, J. M. (2014). Traumatologia da Mão. MedBook.",
]

SAMPLE_QUESITOS_RAW = (
    "6. QUESITOS JUDICIAIS\n\n"
    "QUESITO 1: O periciando sofreu acidente de trabalho em 12/03/2022?\n"
    "R: Sim. O periciando sofreu acidente na data informada, conforme CAT anexada.\n\n"
    "QUESITO 2: Houve consolidação das lesões?\n"
    "R: Sim. A documentação comprova consolidação óssea completa em julho de 2023.\n\n"
)

SAMPLE_EXAME_RAW = (
    "4. EXAME FÍSICO ATUAL\n\n"
    "● Estado Geral: Paciente consciente, orientado.\n"
    "◦ Inspeção: Cicatriz hipertrófica na face anterior do punho esquerdo.\n"
    "◦ Palpação: Dor moderada à palpação da articulação radiocárpica.\n"
    "● Membro Superior Esquerdo: Amplitude de flexão limitada em 50%.\n"
    "◦ Força Muscular: Grau 3/5 para flexão de punho.\n"
)

