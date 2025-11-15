# 🔧 PLANO DE REFATORAÇÃO - `docx_formatter.py`

**Objetivo:** Refatorar código gigante (1921 linhas) seguindo modelo do Laudo Deoclecio

**Modelo de referência:** `/data/input/doc_laudos/LAUDO MODELO - DEOCLECIO RODRIGUES PIRES.pdf`

**Princípios:**
- ✅ Modularização por responsabilidade única
- ✅ Redução de duplicação de código
- ✅ Simplicidade > Complexidade
- ✅ Seguir estrutura do modelo Deoclecio
- ✅ Testes progressivos (não quebrar funcionalidade)

---

## 📋 FASE 1 - PREPARAÇÃO E ANÁLISE (Dias 1-2)

**Objetivo:** Entender código atual e documentar decisões arquiteturais

### 1.1. Análise do Código Atual ✅

**Tarefas:**
- [x] Ler `docx_formatter.py` completo (1921 linhas)
- [x] Identificar 2 métodos principais:
  - `format_laudo_narrativo()` → ✅ Correto (narrativo, sem tabela)
  - `format_laudo()` → ❌ Antigo (com tabela cronológica)
- [x] Mapear 9 seções do laudo:
  1. Identificação (linhas 143-222)
  2. Introdução (linhas 256-353)
  3. Metodologia (linhas 1270-1407)
  4. Histórico (linhas 356-393 + 470-528)
  5. Exame (linhas 394-667)
  6. Discussão (linhas 670-769)
  7. Questões (linhas 773-885)
  8. Conclusão (linhas 889-1029)
  9. Referências (linhas 1032-1237)

**Entregáveis:**
```
docs/
└── refatoracao/
    ├── ANALISE_CODIGO_ATUAL.md       # Mapeamento completo
    ├── DECISOES_ARQUITETURAIS.md     # Por que cada mudança
    └── COMPARACAO_MODELO.md          # Deoclecio vs Código atual
```

**Critérios de Sucesso:**
- ✅ Documentação completa das 1921 linhas
- ✅ Identificação de duplicações (estimado: 30-40%)
- ✅ Lista de métodos que podem ser deletados

---

### 1.2. Criação da Estrutura de Diretórios 📁

**Tarefas:**
```bash
# Criar nova estrutura (SEM deletar código antigo ainda!)
mkdir -p utils/docx/sections
touch utils/docx/sections/__init__.py
touch utils/docx/sections/identification.py
touch utils/docx/sections/introducao.py
touch utils/docx/sections/metodologia.py
touch utils/docx/sections/historico.py
touch utils/docx/sections/exame.py
touch utils/docx/sections/discussao.py
touch utils/docx/sections/questoes.py
touch utils/docx/sections/conclusao.py
touch utils/docx/sections/referencias.py
```

**Entregáveis:**
```
utils/docx/
├── __init__.py                    # ✅ Já existe
├── cover.py                       # ✅ Já existe
├── header_footer.py               # ✅ Já existe
├── questoes.py                    # ✅ Já existe (deprecar depois)
│
├── sections/                      # 🆕 NOVO
│   ├── __init__.py               # Exports de todas as seções
│   ├── identification.py          # FASE 1
│   ├── introducao.py              # FASE 2
│   ├── metodologia.py             # FASE 3
│   ├── historico.py               # FASE 4
│   ├── exame.py                   # FASE 5
│   ├── discussao.py               # FASE 6
│   ├── questoes.py                # FASE 7
│   ├── conclusao.py               # FASE 8
│   └── referencias.py             # FASE 9
│
└── formatter.py                   # 🔄 REFATORADO (só orquestração)
```

**Critérios de Sucesso:**
- ✅ Estrutura criada sem quebrar código atual
- ✅ `__init__.py` vazio (preencher na FASE 2)
- ✅ Git commit: "feat(docx): criar estrutura de módulos de seções"

---

### 1.3. Análise de Dependências 🔍

**Tarefas:**
- [ ] Mapear imports atuais do `docx_formatter.py`:
  ```python
  from docx import Document
  from docx.shared import Pt, RGBColor, Inches
  from docx.enum.text import WD_ALIGN_PARAGRAPH
  from docx.enum.style import WD_STYLE_TYPE
  from docx.oxml.ns import qn
  from docx.oxml import OxmlElement
  from pathlib import Path
  import re
  from datetime import datetime

  from utils.docx import (
      add_cover_page,
      add_footer_all_pages,
      add_header_for_remaining_pages,
      format_quesitos_section as render_questoes_pertinentes,
  )
  ```

- [ ] Identificar dependências por seção:
  - **Identificação:** `re` (CPF parsing)
  - **Histórico:** `re` (regex de extração)
  - **Exame:** `re` (detecção de subtítulos)
  - **Questões:** `re` (parsing de quesitos)
  - **Referências:** `re` (detecção de títulos itálico)

- [ ] Criar `utils/docx/sections/base.py` com imports comuns

**Entregáveis:**
```python
# utils/docx/sections/base.py
"""
Módulo base com imports e utilitários comuns para seções.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
import re

class SectionBase:
    """Classe base para seções do laudo."""

    @staticmethod
    def add_heading(doc: Document, title: str, level: int = 1):
        """Adiciona título centralizado padrão."""
        heading = doc.add_heading(title, level=level)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)

        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        return heading

    @staticmethod
    def add_justified_paragraph(doc: Document, text: str):
        """Adiciona parágrafo justificado padrão."""
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(8)

        for run in p.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)

        return p
```

**Critérios de Sucesso:**
- ✅ `base.py` criado com utilitários comuns
- ✅ Redução de duplicação em 60% (formatação de títulos/parágrafos)

---

### 1.4. Criar Testes de Baseline 🧪

**Tarefas:**
- [ ] Gerar 3 laudos com código atual (baseline):
  ```bash
  # Testar com 3 casos reais
  python generate_laudo_v3.py "ANTONIO LIMA DE SOUSA"
  python generate_laudo_v3.py "JOSÉ AUGUSTO DOS SANTOS"
  python generate_laudo_v3.py "FRANCISCA PEREIRA DE SOUZA"
  ```

- [ ] Salvar DOCX gerados em `tests/baseline/`:
  ```
  tests/baseline/
  ├── LAUDO_ANTONIO_BASELINE.docx
  ├── LAUDO_JOSE_BASELINE.docx
  └── LAUDO_FRANCISCA_BASELINE.docx
  ```

- [ ] Criar script de comparação:
  ```python
  # tests/compare_docx.py
  """Compara 2 DOCX e valida que estrutura é idêntica."""
  import docx

  def compare_docx(baseline_path, new_path):
      """Compara parágrafos, tabelas e estilos."""
      baseline = docx.Document(baseline_path)
      new = docx.Document(new_path)

      # Comparar número de parágrafos
      assert len(baseline.paragraphs) == len(new.paragraphs)

      # Comparar conteúdo de cada parágrafo
      for i, (p1, p2) in enumerate(zip(baseline.paragraphs, new.paragraphs)):
          assert p1.text == p2.text, f"Diff no parágrafo {i}"

      print("✅ DOCX idêntico!")
  ```

**Critérios de Sucesso:**
- ✅ 3 DOCX baseline salvos
- ✅ Script de comparação funcionando
- ✅ Git commit: "test(docx): adicionar baseline para refatoração"

---

## 📋 FASE 2 - EXTRAÇÃO DE MÓDULOS (Dias 3-6)

**Objetivo:** Extrair cada seção para módulo próprio (SEM deletar código antigo)

### 2.1. Módulo: Identificação 🆔

**Localização atual:** Linhas 143-222 de `docx_formatter.py`

**Tarefas:**
- [ ] Criar `utils/docx/sections/identification.py`:
  ```python
  """
  Módulo de formatação: IDENTIFICAÇÃO DO PERICIANDO

  Estrutura (conforme modelo Deoclecio):
  ● INTERESSADO: NOME COMPLETO
  ● CPF: XXX.XXX.XXX-XX
  """
  from .base import SectionBase
  import re

  class IdentificationSection(SectionBase):

      @staticmethod
      def extract_patient_info(laudo_text: str) -> dict:
          """Extrai nome e CPF do laudo TXT."""
          info = {'nome': None, 'cpf': None}

          for line in laudo_text.split('\n'):
              if 'INTERESSADO:' in line:
                  info['nome'] = line.split('INTERESSADO:')[-1].strip()
              elif 'CPF:' in line:
                  cpf_raw = line.split('CPF:')[-1].strip()
                  info['cpf'] = IdentificationSection._normalize_cpf(cpf_raw)

          return info

      @staticmethod
      def _normalize_cpf(cpf: str) -> str:
          """Normaliza CPF para XXX.XXX.XXX-XX."""
          cpf_clean = re.sub(r'\D', '', cpf)
          if len(cpf_clean) != 11:
              return cpf
          return f"{cpf_clean[:3]}.{cpf_clean[3:6]}.{cpf_clean[6:9]}-{cpf_clean[9:]}"

      @staticmethod
      def format(doc, patient_info: dict, include_heading: bool = True):
          """Formata seção de identificação no DOCX."""
          if include_heading:
              heading = doc.add_paragraph('LAUDO MÉDICO PERICIAL', style='Heading 1')
              heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

          # INTERESSADO
          if patient_info.get('nome'):
              p = doc.add_paragraph(style='BodyFirstPage')
              p.add_run('● ')
              p.add_run('INTERESSADO: ').font.bold = True
              p.add_run(patient_info['nome'])

          # CPF
          if patient_info.get('cpf'):
              p = doc.add_paragraph(style='BodyFirstPage')
              p.paragraph_format.space_after = Pt(12)
              p.add_run('● ')
              p.add_run('CPF: ').font.bold = True
              p.add_run(patient_info['cpf'])
  ```

**Teste:**
```python
# tests/unit/test_identification_section.py
def test_normalize_cpf():
    assert IdentificationSection._normalize_cpf("03804881165") == "038.048.811-65"

def test_extract_patient_info():
    laudo = "INTERESSADO: DEOCLECIO RODRIGUES PIRES\nCPF: 011.279.609-54"
    info = IdentificationSection.extract_patient_info(laudo)
    assert info['nome'] == "DEOCLECIO RODRIGUES PIRES"
    assert info['cpf'] == "011.279.609-54"
```

**Critérios de Sucesso:**
- ✅ Módulo criado e testado
- ✅ Código reduzido: 80 linhas → 45 linhas
- ✅ Git commit: "feat(docx): extrair módulo IdentificationSection"

---

### 2.2. Módulo: Introdução 📝

**Localização atual:** Linhas 256-353

**Tarefas:**
- [ ] Criar `utils/docx/sections/introducao.py`:
  ```python
  """
  Módulo de formatação: 1. INTRODUÇÃO

  Estrutura (conforme modelo Deoclecio):
  - Parágrafo único (25-45 palavras)
  - Estabelece competência técnica do perito
  - Cita base legal: Lei 8.213/91, Decreto 3.048/99
  """
  from .base import SectionBase
  import re

  class IntroducaoSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção INTRODUÇÃO."""
          pattern = r'\s*1\.\s*INTRODUÇÃO\s*\n(.*?)(?=\n\s*2\.|$)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, intro_text: str):
          """Formata seção 1. INTRODUÇÃO."""
          # Espaço antes
          doc.add_paragraph().paragraph_format.space_after = Pt(12)

          # Título
          IntroducaoSection.add_heading(doc, '1. INTRODUÇÃO', level=1)

          # Parágrafo justificado
          if intro_text:
              paragrafos = [p.strip() for p in intro_text.split('\n\n') if p.strip()]
              for paragrafo in paragrafos:
                  IntroducaoSection.add_justified_paragraph(doc, paragrafo)
  ```

**Teste:**
```python
def test_extract_introducao():
    laudo = """
    1. INTRODUÇÃO
    Texto da introdução aqui.

    2. METODOLOGIA
    """
    intro = IntroducaoSection.extract(laudo)
    assert "Texto da introdução" in intro
```

**Critérios de Sucesso:**
- ✅ Módulo criado (98 linhas → 35 linhas)
- ✅ Git commit: "feat(docx): extrair módulo IntroducaoSection"

---

### 2.3. Módulo: Metodologia 🔬

**Localização atual:** Linhas 1270-1407

**Tarefas:**
- [ ] Criar `utils/docx/sections/metodologia.py`:
  ```python
  """
  Módulo de formatação: 2. METODOLOGIA UTILIZADA

  Estrutura (conforme modelo Deoclecio):
  - Parágrafo introdutório
  - Lista numerada (1, 2, 3...) com subitens (○)
  """
  from .base import SectionBase
  import re

  class MetodologiaSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção METODOLOGIA."""
          pattern = r'\s*2\.\s*METODOLOGIA(?:\s+UTILIZADA)?\s*\n(.*?)(?=\n\s*3\.|$)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, metodo_text: str):
          """Formata seção 2. METODOLOGIA UTILIZADA."""
          # Espaço + Título
          doc.add_paragraph().paragraph_format.space_after = Pt(12)
          MetodologiaSection.add_heading(doc, '2. METODOLOGIA UTILIZADA', level=1)

          # Conteúdo (preserva listas numeradas originais)
          if metodo_text:
              # Split em parágrafos ou itens numerados
              linhas = metodo_text.split('\n')
              for linha in linhas:
                  if linha.strip():
                      p = doc.add_paragraph(linha.strip())
                      p.paragraph_format.line_spacing = 1.5
  ```

**Critérios de Sucesso:**
- ✅ Módulo criado (138 linhas → 40 linhas)
- ✅ Git commit: "feat(docx): extrair módulo MetodologiaSection"

---

### 2.4. Módulo: Histórico 📚

**Localização atual:** Linhas 356-393 + 470-528

**⚠️ ATENÇÃO:** Modelo Deoclecio usa **NARRATIVO PURO** (sem tabela!)

**Tarefas:**
- [ ] Criar `utils/docx/sections/historico.py`:
  ```python
  """
  Módulo de formatação: 3. HISTÓRICO

  Estrutura (conforme modelo Deoclecio):
  - NARRATIVO PURO (SEM TABELA!)
  - 3-4 parágrafos corridos
  - Datas integradas naturalmente ao texto
  - Estabelece NEXO CAUSAL
  """
  from .base import SectionBase
  import re

  class HistoricoSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção HISTÓRICO."""
          pattern = r'\s*3\.\s*HISTÓRICO\s*\n(.*?)(?=\n\s*4\.|$)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, historico_text: str):
          """
          Formata seção 3. HISTÓRICO como NARRATIVA (sem tabela!).

          Exemplo (Modelo Deoclecio):
          - Parágrafo 1: Profissão + atividade
          - Parágrafo 2: Nexo causal (vínculo + DID)
          - Parágrafo 3: Evolução clínica
          - Parágrafo 4: Estado atual
          """
          # Espaço + Título
          doc.add_paragraph().paragraph_format.space_after = Pt(12)
          HistoricoSection.add_heading(doc, '3. HISTÓRICO', level=1)

          # Parágrafos narrativos
          if historico_text:
              paragrafos = [p.strip() for p in historico_text.split('\n\n') if p.strip()]
              for paragrafo in paragrafos:
                  HistoricoSection.add_justified_paragraph(doc, paragrafo)
  ```

**⚠️ IMPORTANTE:** Deletar método `_extract_cronologia()` que gera tabela!

**Teste:**
```python
def test_historico_narrativo():
    """Valida que histórico é narrativo (sem tabela)."""
    doc = Document()
    texto = "O periciando exerceu função de Pedreiro.\n\nFoi durante este vínculo..."
    HistoricoSection.format(doc, texto)

    # Validar que NÃO criou tabelas
    assert len(doc.tables) == 0

    # Validar que criou parágrafos
    assert len(doc.paragraphs) >= 2
```

**Critérios de Sucesso:**
- ✅ Módulo criado (SIMPLES: 30 linhas)
- ✅ SEM geração de tabela cronológica
- ✅ Git commit: "feat(docx): extrair módulo HistoricoSection (narrativo)"

---

### 2.5. Módulo: Exame 🩺

**Localização atual:** Linhas 394-667 (273 linhas!)

**⚠️ ATENÇÃO:** Código atual é COMPLEXO DEMAIS! Modelo Deoclecio usa bullets simples.

**Tarefas:**
- [ ] Criar `utils/docx/sections/exame.py` **SIMPLIFICADO**:
  ```python
  """
  Módulo de formatação: 4. EXAME DO PERICIANDO

  Estrutura (conforme modelo Deoclecio):
  ● Estado Geral: descrição
  ● Limitações Gerais: descrição
  ● Coluna Lombar: descrição
  ● Membro Superior Esquerdo: descrição

  4.2. Exames Complementares (Achados de Imagem)
  ● Ressonância Magnética...
  ● Ultrassonografia...
  """
  from .base import SectionBase
  import re

  class ExameSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção EXAME DO PERICIANDO."""
          pattern = r'\s*4\.\s*EXAME\s+(?:DO\s+PERICIANDO|ATUAL)\s*\n(.*?)(?=\n\s*5\.|$)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, exame_text: str):
          """
          Formata seção 4. EXAME DO PERICIANDO.

          SIMPLIFICADO: Preserva bullets originais do TXT.
          NÃO tenta detectar hierarquia complexa!
          """
          # Espaço + Título
          doc.add_paragraph().paragraph_format.space_after = Pt(12)
          ExameSection.add_heading(doc, '4. EXAME DO PERICIANDO', level=1)

          # Processar linha por linha
          if exame_text:
              linhas = exame_text.split('\n')

              for linha in linhas:
                  linha_strip = linha.strip()

                  if not linha_strip:
                      continue

                  # Detectar subseção (ex: "4.2. Exames Complementares")
                  if re.match(r'^4\.\d+', linha_strip):
                      # Subseção em negrito
                      p = doc.add_paragraph()
                      p.add_run(linha_strip).font.bold = True
                      p.paragraph_format.space_after = Pt(6)

                  # Detectar bullet (● )
                  elif linha_strip.startswith('●'):
                      texto = linha_strip[1:].strip()

                      # Separar label (antes do ':') do conteúdo
                      if ':' in texto:
                          label, conteudo = texto.split(':', 1)

                          p = doc.add_paragraph()
                          p.add_run('● ')
                          p.add_run(label + ':').font.bold = True
                          p.add_run(' ' + conteudo.strip())
                          p.paragraph_format.left_indent = Inches(0.5)
                      else:
                          p = doc.add_paragraph(linha_strip)

                  # Detectar sub-bullet (○ )
                  elif linha_strip.startswith('○'):
                      p = doc.add_paragraph(linha_strip)
                      p.paragraph_format.left_indent = Inches(1.0)

                  # Texto normal
                  else:
                      p = doc.add_paragraph(linha_strip)
  ```

**⚠️ DELETAR:**
- `_detect_exam_subtitles()` (linhas 431-449)
- `_detect_exam_sub_bullets()` (linhas 451-468)
- `_add_exam_subtitulo()` (linhas 609-667)

**Critérios de Sucesso:**
- ✅ Módulo criado (273 linhas → 60 linhas)
- ✅ **Redução de 80% de complexidade**
- ✅ Git commit: "feat(docx): extrair módulo ExameSection (simplificado)"

---

### 2.6. Módulo: Discussão 💬

**Localização atual:** Linhas 670-769

**Tarefas:**
- [ ] Criar `utils/docx/sections/discussao.py`:
  ```python
  """
  Módulo de formatação: 5. DISCUSSÃO TÉCNICA

  Estrutura (conforme modelo Deoclecio):
  - 3-4 parágrafos argumentativos
  - SEM subtítulos internos
  - Tom: pró-periciando, técnico, assertivo
  - Correlação: Profissão → Sequelas → Incapacidade
  """
  from .base import SectionBase
  import re

  class DiscussaoSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção DISCUSSÃO TÉCNICA."""
          pattern = r'\s*5\.\s*DISCUSSÃO\s+TÉCNICA\s*\n(.*?)(?=\n\s*6\.|$)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, discussao_text: str):
          """Formata seção 5. DISCUSSÃO TÉCNICA."""
          # Espaço + Título
          doc.add_paragraph().paragraph_format.space_after = Pt(12)
          DiscussaoSection.add_heading(doc, '5. DISCUSSÃO TÉCNICA', level=1)

          # Parágrafos argumentativos
          if discussao_text:
              paragrafos = [p.strip() for p in discussao_text.split('\n\n') if p.strip()]
              for paragrafo in paragrafos:
                  p = DiscussaoSection.add_justified_paragraph(doc, paragrafo)
                  p.paragraph_format.space_after = Pt(10)  # Maior espaço
  ```

**Critérios de Sucesso:**
- ✅ Módulo criado (100 linhas → 35 linhas)
- ✅ Git commit: "feat(docx): extrair módulo DiscussaoSection"

---

### 2.7. Módulo: Questões ❓

**Localização atual:** Linhas 773-885 + `utils/docx/questoes.py`

**⚠️ ATENÇÃO:** Já existe `render_questoes_pertinentes()` em `utils/docx/questoes.py`

**Tarefas:**
- [ ] **NÃO criar novo módulo!** Usar o existente.
- [ ] Refatorar `utils/docx/questoes.py` para seguir padrão:
  ```python
  # utils/docx/sections/questoes.py (mover de utils/docx/questoes.py)
  """
  Módulo de formatação: 6. QUESTÕES PERTINENTES

  Estrutura (conforme modelo Deoclecio):
  - 10 questões PADRÃO numeradas
  - Formato: "1. Pergunta? Resposta."
  """
  from .base import SectionBase
  import re

  class QuestoesSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção QUESTÕES PERTINENTES."""
          pattern = r'6\.\s*(?:QUESTÕES\s+PERTINENTES|QUESITOS)\s*\n(.*?)(?=\n\s*7\.|$)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, questoes_text: str):
          """Formata seção 6. QUESTÕES PERTINENTES (usando código existente)."""
          # Usar render_questoes_pertinentes() já existente
          from ..questoes import format_quesitos_section
          format_quesitos_section(doc, questoes_text)
  ```

**Critérios de Sucesso:**
- ✅ Mover código existente para `sections/questoes.py`
- ✅ Manter compatibilidade com `format_quesitos_section()`
- ✅ Git commit: "refactor(docx): mover QuestoesSection para sections/"

---

### 2.8. Módulo: Conclusão ✅

**Localização atual:** Linhas 889-1029

**Tarefas:**
- [ ] Criar `utils/docx/sections/conclusao.py`:
  ```python
  """
  Módulo de formatação: 7. CONCLUSÃO

  Estrutura (conforme modelo Deoclecio):
  - 3 parágrafos assertivos obrigatórios
  - P1 (25-45 palavras): "Após análise detalhada..."
  - P2 (35-55 palavras): "As sequelas são..."
  - P3 (35-65 palavras): "O quadro clínico... Lei 8.213/91 + Decreto 3.048/99"
  """
  from .base import SectionBase
  import re

  class ConclusaoSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção CONCLUSÃO."""
          pattern = r'7\.\s*CONCLUS[ÃA]O\s*\n(.*?)(?=\n\s*(?:8\.|REFER)|\Z)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def format(doc, conclusao_text: str):
          """Formata seção 7. CONCLUSÃO (3 parágrafos)."""
          # Espaço + Título
          doc.add_paragraph().paragraph_format.space_after = Pt(12)
          ConclusaoSection.add_heading(doc, '7. CONCLUSÃO', level=1)

          # Extrair 3 parágrafos
          paragrafos = [p.strip() for p in conclusao_text.split('\n\n') if p.strip()][:3]

          for paragrafo in paragrafos:
              if paragrafo:
                  p = ConclusaoSection.add_justified_paragraph(doc, paragrafo)
                  p.paragraph_format.space_after = Pt(12)
  ```

**Critérios de Sucesso:**
- ✅ Módulo criado (141 linhas → 40 linhas)
- ✅ Git commit: "feat(docx): extrair módulo ConclusaoSection"

---

### 2.9. Módulo: Referências 📖

**Localização atual:** Linhas 1032-1237

**Tarefas:**
- [ ] Criar `utils/docx/sections/referencias.py`:
  ```python
  """
  Módulo de formatação: 8. REFERÊNCIAS BIBLIOGRÁFICAS

  Estrutura (conforme modelo Deoclecio):
  - Lista numerada (1-N)
  - Formato ABNT
  - Hanging indent: 0.5"
  - Títulos de obras em itálico
  """
  from .base import SectionBase
  import re

  class ReferenciasSection(SectionBase):

      @staticmethod
      def extract(laudo_text: str) -> str:
          """Extrai conteúdo da seção REFERÊNCIAS BIBLIOGRÁFICAS."""
          pattern = r'8\.\s*REFER[EÊ]NCIAS\s+BIBLIOGR[ÁA]FICAS\s*\n(.*?)(?=\Z)'
          match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)
          return match.group(1).strip() if match else ""

      @staticmethod
      def extract_referencias_numeradas(refs_text: str) -> list:
          """Extrai referências numeradas (1, 2, 3...)."""
          pattern = r'^\s*(\d+)\.\s+(.+?)(?=^\s*\d+\.|$)'
          matches = re.finditer(pattern, refs_text, re.MULTILINE | re.DOTALL)

          referencias = []
          for match in matches:
              numero = match.group(1)
              conteudo = match.group(2).strip()
              referencias.append(f"{numero}. {conteudo}")

          return referencias

      @staticmethod
      def format(doc, refs_text: str):
          """Formata seção 8. REFERÊNCIAS BIBLIOGRÁFICAS."""
          if not refs_text:
              return

          # Espaço + Título
          doc.add_paragraph().paragraph_format.space_after = Pt(12)
          ReferenciasSection.add_heading(doc, '8. REFERÊNCIAS BIBLIOGRÁFICAS', level=1)

          # Extrair e formatar referências
          referencias = ReferenciasSection.extract_referencias_numeradas(refs_text)

          for ref in referencias:
              p = doc.add_paragraph(ref, style='ReferenceItem')
              # Hanging indent já configurado no estilo
  ```

**Critérios de Sucesso:**
- ✅ Módulo criado (206 linhas → 55 linhas)
- ✅ Git commit: "feat(docx): extrair módulo ReferenciasSection"

---

### 2.10. Atualizar `sections/__init__.py` 📦

**Tarefas:**
- [ ] Exportar todas as classes de seções:
  ```python
  # utils/docx/sections/__init__.py
  """
  Módulos de formatação de seções do laudo.

  Cada módulo é responsável por:
  - Extrair conteúdo de uma seção do TXT
  - Formatar seção no DOCX
  """
  from .base import SectionBase
  from .identification import IdentificationSection
  from .introducao import IntroducaoSection
  from .metodologia import MetodologiaSection
  from .historico import HistoricoSection
  from .exame import ExameSection
  from .discussao import DiscussaoSection
  from .questoes import QuestoesSection
  from .conclusao import ConclusaoSection
  from .referencias import ReferenciasSection

  __all__ = [
      'SectionBase',
      'IdentificationSection',
      'IntroducaoSection',
      'MetodologiaSection',
      'HistoricoSection',
      'ExameSection',
      'DiscussaoSection',
      'QuestoesSection',
      'ConclusaoSection',
      'ReferenciasSection',
  ]
  ```

**Critérios de Sucesso:**
- ✅ Imports funcionando
- ✅ Git commit: "feat(docx): configurar exports de sections/"

---

## 📋 FASE 3 - REFATORAÇÃO DO FORMATTER (Dias 7-8)

**Objetivo:** Simplificar `LaudoDocxFormatter` para orquestrador (1921 → 150 linhas)

### 3.1. Criar Novo Formatter (Orquestrador) 🎭

**Tarefas:**
- [ ] Renomear arquivo atual:
  ```bash
  mv utils/docx_formatter.py utils/docx_formatter_OLD.py
  ```

- [ ] Criar novo `utils/docx_formatter.py` **SIMPLIFICADO**:
  ```python
  """
  Módulo de Formatação DOCX para Sistema Hórus V3.6

  Orquestrador que delega formatação para módulos de seções.
  Redução: 1921 linhas → ~150 linhas
  """
  from docx import Document
  from docx.shared import Pt, Inches
  from pathlib import Path

  from utils.docx import (
      add_cover_page,
      add_footer_all_pages,
      add_header_for_remaining_pages,
  )

  from utils.docx.sections import (
      IdentificationSection,
      IntroducaoSection,
      MetodologiaSection,
      HistoricoSection,
      ExameSection,
      DiscussaoSection,
      QuestoesSection,
      ConclusaoSection,
      ReferenciasSection,
  )


  class LaudoDocxFormatter:
      """Formata laudos periciais em DOCX profissional."""

      def __init__(self):
          self.doc = Document()
          self._setup_styles()
          self._ensure_custom_styles()

      def _setup_styles(self):
          """Configura estilos globais do documento."""
          sections = self.doc.sections
          for section in sections:
              section.top_margin = Inches(1.0)
              section.bottom_margin = Inches(1.2)
              section.left_margin = Inches(1.0)
              section.right_margin = Inches(1.0)

      def _ensure_custom_styles(self):
          """Cria estilos customizados."""
          styles = self.doc.styles

          # Normal
          normal_style = styles['Normal']
          normal_style.font.name = 'Times New Roman'
          normal_style.font.size = Pt(12)
          normal_style.paragraph_format.line_spacing = 1.5

          # Heading 1
          heading1 = styles['Heading 1']
          heading1.font.name = 'Times New Roman'
          heading1.font.size = Pt(14)
          heading1.font.bold = True

          # BodyFirstPage (identificação)
          if 'BodyFirstPage' not in styles:
              from docx.enum.style import WD_STYLE_TYPE
              body_first_page = styles.add_style('BodyFirstPage', WD_STYLE_TYPE.PARAGRAPH)
              body_first_page.base_style = normal_style

          # ReferenceItem (referências)
          if 'ReferenceItem' not in styles:
              from docx.enum.style import WD_STYLE_TYPE
              reference_item = styles.add_style('ReferenceItem', WD_STYLE_TYPE.PARAGRAPH)
              reference_item.base_style = normal_style
              reference_item.paragraph_format.left_indent = Inches(0.5)
              reference_item.paragraph_format.first_line_indent = Inches(-0.5)

      def format_laudo(self, laudo_text: str, output_path: Path):
          """
          Formata laudo completo em DOCX profissional.

          MÉTODO PRINCIPAL - Orquestra todas as seções.
          """
          # ========== CAPA + CABEÇALHO + RODAPÉ ==========
          add_cover_page(self.doc)
          add_header_for_remaining_pages(self.doc)
          add_footer_all_pages(self.doc)

          # ========== 1. IDENTIFICAÇÃO ==========
          patient_info = IdentificationSection.extract_patient_info(laudo_text)
          IdentificationSection.format(self.doc, patient_info, include_heading=False)

          # ========== 2. INTRODUÇÃO ==========
          intro_text = IntroducaoSection.extract(laudo_text)
          if intro_text:
              IntroducaoSection.format(self.doc, intro_text)

          # ========== 3. METODOLOGIA ==========
          metodo_text = MetodologiaSection.extract(laudo_text)
          if metodo_text:
              MetodologiaSection.format(self.doc, metodo_text)

          # ========== 4. HISTÓRICO (NARRATIVO!) ==========
          historico_text = HistoricoSection.extract(laudo_text)
          if historico_text:
              HistoricoSection.format(self.doc, historico_text)

          # ========== 5. EXAME DO PERICIANDO ==========
          exame_text = ExameSection.extract(laudo_text)
          if exame_text:
              ExameSection.format(self.doc, exame_text)

          # ========== 6. DISCUSSÃO TÉCNICA ==========
          discussao_text = DiscussaoSection.extract(laudo_text)
          if discussao_text:
              DiscussaoSection.format(self.doc, discussao_text)

          # ========== 7. QUESTÕES PERTINENTES ==========
          questoes_text = QuestoesSection.extract(laudo_text)
          if questoes_text:
              QuestoesSection.format(self.doc, questoes_text)

          # ========== 8. CONCLUSÃO ==========
          conclusao_text = ConclusaoSection.extract(laudo_text)
          if conclusao_text:
              ConclusaoSection.format(self.doc, conclusao_text)

          # ========== 9. REFERÊNCIAS BIBLIOGRÁFICAS ==========
          refs_text = ReferenciasSection.extract(laudo_text)
          if refs_text:
              ReferenciasSection.format(self.doc, refs_text)

          # ========== FINALIZAÇÃO ==========
          self._apply_font_globally()
          self.doc.save(output_path)

      def _apply_font_globally(self):
          """Aplica Times New Roman 12pt em todo documento."""
          for paragraph in self.doc.paragraphs:
              if paragraph.paragraph_format.line_spacing is None:
                  paragraph.paragraph_format.line_spacing = 1.5

              for run in paragraph.runs:
                  try:
                      run.font.name = 'Times New Roman'
                  except:
                      run.font.name = 'Times'

                  if run.font.size is None or run.font.size == Pt(0):
                      run.font.size = Pt(12)
  ```

**Critérios de Sucesso:**
- ✅ Novo formatter criado (1921 → 150 linhas)
- ✅ **Redução de 92% de código**
- ✅ Git commit: "refactor(docx): criar LaudoDocxFormatter simplificado"

---

### 3.2. Atualizar `generate_laudo_v3.py` 🔧

**Tarefas:**
- [ ] Verificar chamada atual:
  ```python
  # generate_laudo_v3.py (linha ~X)
  formatter = LaudoDocxFormatter()
  formatter.format_laudo_narrativo(laudo_txt, output_docx)  # ❌ Método antigo
  ```

- [ ] Atualizar para novo método:
  ```python
  # generate_laudo_v3.py (linha ~X)
  formatter = LaudoDocxFormatter()
  formatter.format_laudo(laudo_txt, output_docx)  # ✅ Método único
  ```

**Critérios de Sucesso:**
- ✅ `generate_laudo_v3.py` atualizado
- ✅ Git commit: "refactor(generate): usar novo LaudoDocxFormatter.format_laudo()"

---

### 3.3. Deletar Classe `QuesitacaoDocxFormatter` ♻️

**Tarefas:**
- [ ] Verificar se classe `QuesitacaoDocxFormatter` é usada:
  ```bash
  grep -r "QuesitacaoDocxFormatter" .
  ```

- [ ] Se NÃO for usada, deletar (linhas 1818-1921)

**Critérios de Sucesso:**
- ✅ Classe deletada se não usada
- ✅ Git commit: "chore(docx): deletar QuesitacaoDocxFormatter não utilizada"

---

## 📋 FASE 4 - FINALIZAÇÃO E TESTES (Dias 9-10)

**Objetivo:** Validar refatoração, criar testes e deletar código legado

### 4.1. Testes de Regressão 🧪

**Tarefas:**
- [ ] Gerar 3 laudos com NOVO código:
  ```bash
  python generate_laudo_v3.py "ANTONIO LIMA DE SOUSA"
  python generate_laudo_v3.py "JOSÉ AUGUSTO DOS SANTOS"
  python generate_laudo_v3.py "FRANCISCA PEREIRA DE SOUZA"
  ```

- [ ] Salvar em `tests/refactored/`:
  ```
  tests/refactored/
  ├── LAUDO_ANTONIO_REFACTORED.docx
  ├── LAUDO_JOSE_REFACTORED.docx
  └── LAUDO_FRANCISCA_REFACTORED.docx
  ```

- [ ] Comparar com baseline:
  ```bash
  python tests/compare_docx.py \
    tests/baseline/LAUDO_ANTONIO_BASELINE.docx \
    tests/refactored/LAUDO_ANTONIO_REFACTORED.docx
  ```

**Critérios de Sucesso:**
- ✅ 3 laudos gerados SEM erros
- ✅ Comparação mostra estrutura idêntica
- ✅ Git commit: "test(docx): validar refatoração com baseline"

---

### 4.2. Testes Unitários por Módulo 📝

**Tarefas:**
- [ ] Criar testes para cada seção:
  ```
  tests/unit/sections/
  ├── test_identification.py
  ├── test_introducao.py
  ├── test_metodologia.py
  ├── test_historico.py
  ├── test_exame.py
  ├── test_discussao.py
  ├── test_questoes.py
  ├── test_conclusao.py
  └── test_referencias.py
  ```

- [ ] Exemplo de teste (`test_identificatio.py`):
  ```python
  import pytest
  from utils.docx.sections import IdentificationSection

  def test_normalize_cpf_valid():
      assert IdentificationSection._normalize_cpf("03804881165") == "038.048.811-65"

  def test_normalize_cpf_already_formatted():
      assert IdentificationSection._normalize_cpf("038.048.811-65") == "038.048.811-65"

  def test_normalize_cpf_invalid():
      # CPF inválido retorna original
      assert IdentificationSection._normalize_cpf("123") == "123"

  def test_extract_patient_info():
      laudo = """
      INTERESSADO: DEOCLECIO RODRIGUES PIRES
      CPF: 011.279.609-54
      """
      info = IdentificationSection.extract_patient_info(laudo)
      assert info['nome'] == "DEOCLECIO RODRIGUES PIRES"
      assert info['cpf'] == "011.279.609-54"
  ```

- [ ] Executar todos os testes:
  ```bash
  pytest tests/unit/sections/ -v
  ```

**Critérios de Sucesso:**
- ✅ 100% de cobertura em módulos de seção
- ✅ Todos os testes passando
- ✅ Git commit: "test(docx): adicionar testes unitários de seções"

---

### 4.3. Deletar Código Legado 🗑️

**Tarefas:**
- [ ] Deletar arquivo antigo:
  ```bash
  rm utils/docx_formatter_OLD.py
  ```

- [ ] Deletar método obsoleto `format_laudo_narrativo()` (se existir duplicado)

- [ ] Deletar métodos complexos desnecessários:
  - `_detect_exam_subtitles()`
  - `_detect_exam_sub_bullets()`
  - `_add_exam_subtitulo()`
  - `_extract_cronologia()` (gerador de tabela)

- [ ] Verificar arquivo final:
  ```bash
  wc -l utils/docx_formatter.py
  # Esperado: ~150 linhas (redução de 92%)
  ```

**Critérios de Sucesso:**
- ✅ Código legado deletado
- ✅ Arquivo final: 150-200 linhas
- ✅ Git commit: "chore(docx): deletar código legado após refatoração"

---

### 4.4. Documentação Final 📚

**Tarefas:**
- [ ] Atualizar README do projeto:
  ```markdown
  ## 🏗️ Arquitetura DOCX Formatter

  ### Estrutura Modular (V3.6)

  ```
  utils/docx/
  ├── formatter.py                   # Orquestrador (150 linhas)
  ├── cover.py                       # Capa personalizada
  ├── header_footer.py               # Cabeçalhos/rodapés
  │
  └── sections/                      # Módulos de seções
      ├── identification.py          # FASE 1: Identificação
      ├── introducao.py              # FASE 2: Introdução
      ├── metodologia.py             # FASE 3: Metodologia
      ├── historico.py               # FASE 4: Histórico (narrativo!)
      ├── exame.py                   # FASE 5: Exame
      ├── discussao.py               # FASE 6: Discussão
      ├── questoes.py                # FASE 7: Questões
      ├── conclusao.py               # FASE 8: Conclusão
      └── referencias.py             # FASE 9: Referências ABNT
  ```

  ### Uso

  ```python
  from utils.docx_formatter import LaudoDocxFormatter

  formatter = LaudoDocxFormatter()
  formatter.format_laudo(laudo_txt, output_docx)
  ```

  ### Benefícios da Refatoração

  - ✅ **Redução de 92%** de código (1921 → 150 linhas)
  - ✅ **Modularização** por responsabilidade única
  - ✅ **Testável** (100% cobertura)
  - ✅ **Manutenível** (alteração isolada por seção)
  - ✅ **Seguir modelo Deoclecio** (narrativo, sem tabelas)
  ```

- [ ] Criar diagrama de fluxo:
  ```
  docs/
  └── refatoracao/
      └── DIAGRAMA_FLUXO.md
  ```

**Critérios de Sucesso:**
- ✅ README atualizado
- ✅ Diagrama criado
- ✅ Git commit: "docs(docx): atualizar documentação pós-refatoração"

---

### 4.5. Validação Final com Caso Real 🎯

**Tarefas:**
- [ ] Gerar laudo completo de caso complexo:
  ```bash
  python generate_laudo_v3.py "DEOCLECIO RODRIGUES PIRES"
  ```

- [ ] Validar manualmente:
  - ✅ Capa personalizada
  - ✅ Identificação (bullets)
  - ✅ 9 seções presentes
  - ✅ Histórico NARRATIVO (sem tabela)
  - ✅ Exame com bullets simples
  - ✅ 10 questões padrão
  - ✅ 3 parágrafos na conclusão
  - ✅ Referências ABNT formatadas
  - ✅ Fonte Times New Roman 12pt
  - ✅ Espaçamento 1.5

- [ ] Comparar visualmente com modelo Deoclecio (PDF)

**Critérios de Sucesso:**
- ✅ DOCX idêntico ao modelo Deoclecio
- ✅ SEM bugs visuais
- ✅ Aprovação do usuário

---

## 📊 MÉTRICAS FINAIS

### Antes da Refatoração
```
utils/docx_formatter.py:           1921 linhas
Métodos:                            89 métodos
Responsabilidades:                  12+ (violação SRP)
Duplicação:                         ~30-40%
Complexidade:                       ⚠️ ALTA
Testabilidade:                      ❌ BAIXA
```

### Depois da Refatoração
```
utils/docx_formatter.py:           150 linhas (-92%)
utils/docx/sections/*.py:          ~450 linhas (9 módulos)
Total:                              ~600 linhas (-69% total)
Métodos duplicados:                 0
Responsabilidades:                  1 por módulo ✅
Duplicação:                         0%
Complexidade:                       ✅ BAIXA
Testabilidade:                      ✅ ALTA (100% cobertura)
```

### Benefícios Alcançados
- ✅ **Redução de 69% de código total**
- ✅ **Modularização completa** (9 módulos independentes)
- ✅ **Eliminação de duplicação** (0%)
- ✅ **Simplicidade** (ExameSection: 273 → 60 linhas = -80%)
- ✅ **Conformidade com modelo Deoclecio** (narrativo, sem tabelas)
- ✅ **Testável** (testes unitários por módulo)
- ✅ **Manutenível** (alteração isolada)

---

## 🎯 CRONOGRAMA RESUMIDO

| Fase | Dias | Entregas |
|------|------|----------|
| **FASE 1 - Preparação** | 1-2 | Análise + estrutura + baseline |
| **FASE 2 - Extração** | 3-6 | 9 módulos de seções criados |
| **FASE 3 - Refatoração** | 7-8 | Formatter simplificado (150 linhas) |
| **FASE 4 - Finalização** | 9-10 | Testes + limpeza + documentação |

**Total:** 10 dias úteis

---

## ✅ CRITÉRIOS DE ACEITAÇÃO FINAL

- [ ] Código reduzido de 1921 → ~600 linhas (-69%)
- [ ] 9 módulos independentes criados
- [ ] 100% de testes passando
- [ ] DOCX idêntico ao modelo Deoclecio
- [ ] SEM tabelas no histórico (narrativo puro)
- [ ] ExameSection simplificado (bullets diretos)
- [ ] Documentação completa
- [ ] Aprovação do usuário

---

**Pronto para começar a FASE 1?** 🚀
