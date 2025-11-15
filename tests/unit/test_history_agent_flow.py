from agents.history_agent_v3_5 import HistoryAgentV35
from agents.claude_extractor_agent import MedicalData, PatientIdentification, AccidentInfo, MedicalDiagnosis


def build_medical_data():
    return MedicalData(
        identificacao=PatientIdentification(
            nome='Cristiano Borges de Souza',
            sexo='M',
            idade_atual=39,
            profissao='TRABALHADOR RURAL',
        ),
        acidente=AccidentInfo(
            data='data não especificada no documento',
            tipo='Acidente de moto',
            circunstancias='PERDEU O CONTROLE DA MOTO EM UMA GRUTA E CAIU',
            local='Dentro da propriedade',
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal='S52',
            cid_secundarios=[],
            descricao_diagnostico='Fratura de rádio e ulna',
            diagnosticos_texto=[],
            sequelas=[
                'Não pode pegar peso',
                'Não pode levantar nada acima da cabeça',
                'Sente muita dor no frio e à noite',
            ],
        ),
        tratamentos=['Tratamento cirúrgico com placas e parafusos'],
        limitacoes_funcionais=[
            'Não pode pegar peso',
            'Não pode levantar nada acima da cabeça',
            'Sente muita dor no frio e à noite',
        ],
    )


def test_history_agent_generates_cohesive_text():
    agent = HistoryAgentV35()
    data = build_medical_data()

    result = agent.process(data)
    assert result.success, result.error

    texto = result.data
    assert texto.count('Após o período inicial de tratamento') <= 1
    assert 'Desde a conclusão do tratamento' in texto
    assert 'pERDEU' not in texto

