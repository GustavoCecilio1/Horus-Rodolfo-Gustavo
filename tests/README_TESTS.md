# 🧪 HÓRUS - Suíte de Testes do Pipeline de Laudos

**Última atualização:** 15/11/2025 15:45 BRT  
**Responsável:** Dr. Rodolfo Cecílio Filho + Copilot (Claude Sonnet 4.5)

---

## 📋 Visão Geral

A suíte de testes cobre três camadas principais do pipeline Hórus:

- **Unit (`-m unit`)** – validações rápidas de utilitários, agentes template, formatadores DOCX e validações de consistência.
- **Integration (`-m integration`)** – fluxos que combinam múltiplos agentes sem depender de APIs externas, com foco especial em geração de DOCX.
- **DOCX End-to-End (`-m docx`)** – teste determinístico que percorre o pipeline a partir dos PDFs em `data/input/_doc_cases`, gera TXT/DOCX/OCR e verifica cabeçalhos, seções e metadados.

> Smoke tests com APIs reais permanecem desativados por padrão e só devem ser executados manualmente em ambiente controlado.

---

## 🗂️ Estrutura atual

```
tests/
├── conftest.py
├── README_TESTS.md                # Este arquivo
├── fixtures/
│   ├── docx_samples.py            # Textos padrão para testes DOCX
│   └── test_antonio.py
├── integration/
│   └── test_docx_generation.py    # NOVO: teste E2E DOCX offline
├── unit/
│   ├── ocr/                        # NOVO: providers + router híbrido
│   ├── test_docx_*                 # Cobertura detalhada do formatter
│   └── demais testes utilitários
├── test_conclusion_no_prognosis.py
├── test_fase_1_validation.py
├── test_fase_2_history.py
├── test_history_atribuicao_validacao.py
├── test_physical_exam_proibicoes.py
├── test_physical_exam_prompt.py
├── test_refinement_agent.py
├── test_sequelas_funcionais.py
└── ...
```

---

## 🚀 Execução rápida

```bash
# Suíte completa (unit + integration + docx)
python3 -m pytest -v

# OCR híbrido / router
python3 -m pytest tests/unit/ocr -v

# Apenas integração DOCX (utiliza stubs determinísticos)
python3 -m pytest tests/integration/test_docx_generation.py -v

# Executar por marcador
python3 -m pytest -m unit
python3 -m pytest -m integration
python3 -m pytest -m docx

# Com relatório de cobertura (pasta htmlcov/)
python3 -m pytest --cov=agents --cov=utils --cov-report=html
```

Marcadores registrados no `pytest.ini`:

- `unit` – testes rápidos sem dependências externas (inclui `unit/ocr`).
- `integration` – cenários multi-agente sem chamadas a APIs.
- `docx` – geração completa de DOCX usando PDFs reais com stubs offline.
- `slow` – cenários acima de 1s (ex.: prompts completos).
- `api` – reservado para futuros testes que exigirem chave Claude (desativado por padrão).

---

## 🧩 Detalhe do teste DOCX E2E

- **Arquivo:** `tests/integration/test_docx_generation.py`
- **Objetivo:** validar que o pipeline gera laudos TXT/DOCX consistentes, com cabeçalhos internos limpos e metadados esperados, sem depender de rede.
- **Como funciona:**
  1. Stubs (`_StubClaudeExtractorAgent`, `_StubPhysicalExamAgent`, etc.) substituem agentes que chamam a API da Anthropic.
  2. Cada stub devolve `AgentResult` com texto e metadados determinísticos reutilizando fixtures de `docx_samples.py`.
  3. O teste percorre todos os PDFs em `data/input/_doc_cases`, forçando `GOOGLE_VISION_OCR_FORCE=0` para garantir execução offline.
  4. Após a geração, o teste abre o `.docx` com `python-docx` e garante:
     - presença do título e das seções “4. EXAME FÍSICO ATUAL” e “6. RESPOSTAS AOS QUESITOS...”
     - ausência de “LAUDO MÉDICO PERICIAL” em cabeçalhos de páginas internas
     - registro do ganho de score após o refinamento (QC v1 → QC v2)

> Todos os artefatos são gravados em um diretório temporário via monkeypatch de `OUTPUT_DIR`, evitando poluir `data/output/` durante a execução dos testes.

---

## 🔄 Fluxo sugerido antes de cada commit

1. `pytest -m unit` – deve ser instantâneo; garante validações básicas.
2. `pytest -m integration` – cobre cenários de história, exame físico, refinamento.
3. `pytest -m docx` – assegura geração DOCX end-to-end.
4. `pytest --durations=10` – monitora testes mais lentos.
5. (Opcional) `pytest --cov=agents --cov-report=term-missing` – audita cobertura.

Caso algum teste dependa de credenciais (ex.: `PhysicalExamAgent` real), certifique-se de definir `ANTHROPIC_API_KEY`. Nos testes `docx`, isso não é necessário graças aos stubs.

---

## 📝 Convenções e boas práticas

- **AAA (Arrange / Act / Assert)** em todos os testes.
- **Docstrings curtas** descrevendo a intenção do teste.
- **Fixtures reutilizáveis** ficam em `tests/fixtures/` e devem ser importadas quando o conteúdo for compartilhado.
- **Monkeypatch controlado:** sempre limitar ao escopo do teste, com restauração automática do pytest.
- **Outputs temporários:** usar `tmp_path` / `tmp_path_factory` para qualquer escrita em disco durante os testes.

Checklist rápida para novos PRs:

- [ ] Todos os testes passam (`pytest -v`).
- [ ] Cobertura ≥ 65% (meta atual do projeto) sem quedas inesperadas.
- [ ] Nenhum teste depende de rede não-mockada.
- [ ] Documentação (README/STATUS/memory) atualizada quando o comportamento do pipeline muda.

---

## 🛠️ Ferramentas úteis

- `pytest --lf` – roda apenas os testes que falharam na execução anterior.
- `pytest --ff` – repete testes falhos primeiro.
- `pytest -s` – mantém prints/logs para depuração pontual.
- `pytest --maxfail=1` – interrompe na primeira falha (ideal para TDD).

---

## 🆘 Troubleshooting

| Problema | Causa provável | Solução rápida |
|----------|----------------|----------------|
| `ModuleNotFoundError` | pytest executado fora da raiz | `cd /Users/trkia/Desktop/super_agentes_claude/horus_super_agentes` |
| Erro de OCR | `GOOGLE_VISION_OCR_FORCE` ativo sem credenciais | Definir `GOOGLE_VISION_OCR_FORCE=0` ou configurar credenciais Google |
| Teste DOCX demora / falha | PDF requer OCR pesado ou stubs não aplicados | Garantir uso do marcador `docx` e que o teste carregou os stubs (ver log do pytest) |
| Falha em refinamento | QC v2 não encontrou melhoria | Verificar se o stub de `QualityControlAgent` está retornando score maior no segundo ciclo |
| `Falha ao inicializar OCR híbrido` | Bibliotecas `openai`, `google-cloud-documentai` ou `Pillow` ausentes | Rodar `pip install -r requirements.txt` e validar com `python3 scripts/validate_ocr_apis.py` |

---

## 📚 Referências rápidas

- `.claude/memory.md` – decisões de arquitetura e lições aprendidas.
- `README.md` – visão geral do pipeline e requisitos.
- `STATUS.md` – métricas atualizadas e próximos passos.
- `utils/docx/` – implementações do formatter, cabeçalhos e layouts.

---

**Próxima revisão deste documento:** após expandir a suíte docx com cenários de layout (`classic`, `modern`, `minimal`).
