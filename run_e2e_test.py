from pathlib import Path
from generate_laudo_v3 import generate_laudo_v3

pdf_path = Path("/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/data/input/_doc_cases/Deoclecio.pdf")
golden_file_path = Path("/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/tests/fixtures/golden_laudo_deoclecio.txt")
golden_file_path.parent.mkdir(exist_ok=True, parents=True)

generate_laudo_v3(pdf_path, output_path=golden_file_path)