from pathlib import Path

from docx import Document

from utils.docx_formatter import LaudoDocxFormatter


SAMPLE_LAUDO = """
INTERESSADO: João Silva
CPF: 123.456.789-00

1. INTRODUÇÃO
Texto introdutório.

2. METODOLOGIA UTILIZADA
Descrição da metodologia aplicada.

3. HISTÓRICO DO CASO
Evento inicial em 2022.

4. EXAME FÍSICO ATUAL
● Estado Geral: consciente.

5. DISCUSSÃO TÉCNICA
Discussão detalhada.

6. QUESITOS JUDICIAIS
QUESITO 1: Pergunta?
R: Sim.

7. CONCLUSÃO
Conclusão objetiva.

8. REFERÊNCIAS BIBLIOGRÁFICAS
BRASIL. Decreto nº 3.048/1999.
"""


def test_format_laudo_narrativo_does_not_add_horizontal_line(tmp_path):
    formatter = LaudoDocxFormatter()
    output_path = tmp_path / 'laudo.docx'

    formatter.format_laudo_narrativo(SAMPLE_LAUDO, output_path)

    document = Document(output_path)
    xml = document._element.xml
    assert 'w:color="4472C4"' not in xml, 'Linhas horizontais azuis não devem ser adicionadas.'


