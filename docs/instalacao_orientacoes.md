# Guia de Instalação e Configuração – Hórus Super Agentes

Este documento consolida tudo o que você precisa levantar ou preparar antes de colocar o pipeline em funcionamento.

## 1. Ambiente Base
- Sistema operacional recomendado: macOS ou Linux (testado no macOS Sonoma 14).
- Python 3.12+ instalado (confira com `python3 --version`).
- Pip atualizado (`python3 -m pip install --upgrade pip`).
- Git configurado para clonar o repositório.

## 2. Requisitos do Sistema
- 4 GB de RAM livres para rodar OCR e geração de laudos.
- Espaço em disco: ~2 GB para dependências, cache de OCR e laudos gerados.
- Acesso à internet para baixar dependências e chamar APIs (Claude/Google Vision).

## 3. Dependências Nativas
Instale os pacotes nativos que sustentam as bibliotecas Python:

```bash
# macOS
brew install tesseract
brew install poppler

# Linux (Debian/Ubuntu)
sudo apt-get update
sudo apt-get install -y tesseract-ocr poppler-utils
```

## 4. Dependências Python
Dentro da pasta do projeto:
```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS/Linux
pip install -r requirements.txt
```

As bibliotecas principais incluem `python-docx`, `pypdf`, `pdf2image`, `google-cloud-vision`, entre outras.

## 5. Serviços Externos e Credenciais
- **Claude (Anthropic)**: garantir que as chaves estejam configuradas conforme o fluxo do projeto (normalmente via variáveis de ambiente ou arquivos de configuração internos).
- **Google Vision OCR**: exportar o JSON de credenciais de serviço e apontar a variável `GOOGLE_APPLICATION_CREDENTIALS` para esse arquivo.

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/caminho/para/service-account.json"
```

## 6. Variáveis de Ambiente Importantes
- `GOOGLE_VISION_OCR_FORCE=1` (padrão) força OCR em todos os PDFs, garantindo extração máxima.
- `HORUS_OCR_CACHE_DIR` (opcional) para customizar a pasta de cache do OCR (por padrão `data/cache/google_vision`).
- Outras variáveis específicas do pipeline podem ser definidas nos scripts de execução (consulte `generate_laudo_v3.py`).

## 7. Estrutura de Pastas Essenciais
- `data/input/` – PDFs e documentos de entrada (_doc_cases, doc_laudos, etc.).
- `data/output/` – resultados gerados (laudo TXT, DOCX, quesitos, relatórios QC).
- `data/cache/google_vision/` – cache do OCR Google Vision.
- `utils/` – bibliotecas locais (formatter DOCX, document loader, agentes, etc.).
- `agents/` – componentes multi-agente usados na geração do laudo.

Garanta que essas pastas existam ou use os `.gitkeep` já presentes.

## 8. Checagens Após Instalação
1. Ative o ambiente virtual e rode um smoke test:
   ```bash
   python3 -m pytest tests/unit/test_docx_headers_footers.py
   ```
2. Gere um laudo de teste para confirmar OCR + formatter:
   ```bash
   python3 generate_laudo_v3.py --input "data/input/_doc_cases/RESUMO DE CASO HAROLDO DOS SANTOS SILVA.pdf" --docx
   ```
3. Verifique se o DOCX gerado apresenta cabeçalhos, formatação e rodapé conforme esperado.

## 9. Problemas Comuns e Diagnóstico
| Sintoma | Possível causa | Como resolver |
|--------|----------------|----------------|
| `ModuleNotFoundError` | Ambiente virtual não ativado ou libs não instaladas | Ative `.venv` e rode `pip install -r requirements.txt` |
| `google.auth.exceptions.DefaultCredentialsError` | Variável `GOOGLE_APPLICATION_CREDENTIALS` ausente | Exporte a variável apontando para o JSON do serviço |
| OCR lento ou falhando | Dependência nativa ausente (Poppler/Tesseract) | Reinstale conforme seção 3 |
| DOCX sem títulos coloridos | Layout padrão `classic` ou headings desativados | Gerar com `show_section_headings=True` ou escolher layout `modern` |

## 10. Próximos Passos
- Documente credenciais e chaves em local seguro.
- Configure pipelines de teste (ex.: `pytest -k docx`) para validar alterações do formatter.
- Quando o documento de especificação estiver pronto, atualize o design system (`utils/docx/layouts.py`) para refletir cores, fontes e margens finais.

> **Dica:** mantenha este guia sincronizado com o README/STATUS do projeto para que toda a equipe continue alinhada.
