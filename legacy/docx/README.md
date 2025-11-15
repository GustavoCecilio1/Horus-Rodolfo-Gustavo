# Legacy DOCX Formatter Artifacts

Este diretório guarda a implementação antiga do formatter DOCX (pré-refatoração V3.7)
 juntamente com suites de teste que validavam o layout anterior. Foram movidos para
 fora do caminho principal para evitar execuções acidentais durante o desenvolvimento
 atual.

- `docx_formatter_LEGACY_backup.py`: classe `LaudoDocxFormatter` antiga (2k linhas).
- `tests/`: cenários de validação das fases 4-9 e testes unitários que exigem a
  estrutura anterior (capa com placeholders, headings duplicados etc.).

Os arquivos ficam disponíveis apenas como referência histórica. Novos trabalhos
 devem usar o formatter atual em `utils/docx_formatter.py` e os testes da pasta
 `tests/` principal.
