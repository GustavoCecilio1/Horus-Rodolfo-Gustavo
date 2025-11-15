# Plano_05-11_Copilot

Documento inicial para alinhar expectativas, cronograma, responsáveis e fluxo técnico das frentes críticas do Horus. O material serve como base de debate: todos os prazos, responsáveis e entregáveis podem (e devem) ser ajustados em conjunto com as equipes envolvidas.

## 1. Contexto e Objetivos
- **Propósito geral:** organizar o pipeline de preparação, execução e revisão do Horus 2, garantindo produção consistente dos insumos, qualidade operacional e validação dos agentes.
- **Escopo:** sete frentes principais — planejamento com agente, design profissional do DOCX, laudos de testes completos, testes de conectividade dos agentes, reformulação de prompts, refatoração do agente final e soluções de OCR para digitalização de documentos.
- **Resultados esperados:** visibilidade do cronograma, clareza de papéis e responsabilidades, lista de dependências técnicas e riscos, feeds de debate para ajustes antes da execução.

## 2. Resumo das Frentes e Entregáveis
| Frente | Objetivo estratégico | Entregáveis principais | Dependências chave | Responsável primário (proposto) |
| --- | --- | --- | --- | --- |
| 1. Planejamento com agente (preparação documental) | Garantir entrada padronizada e completa no Horus 2 | Guia instrutivo para equipe de preparação; checklist de insumos; matriz de versionamento | Clareza sobre formatos exigidos pelo Horus; acesso a templates e exemplos validados | Rodolfo
| 2. Profissionalização do design DOCX | Elevar padrão visual e coerência dos relatórios | Template DOCX master; estilos tipográficos; manual breve de aplicação | Branding guidelines; feedback da equipe médica/usuária | Rodolfo
| 3. Laudos de testes completos | Garantir rastreabilidade de testes regressivos e exploratórios | Modelo de laudo; relatório piloto das execuções de QA; repositório de evidências | Ambiente de QA disponível; scripts de testes; logging centralizado | Rodolfo
| 4. Testes e verificação dos agentes | Assegurar que todos os agentes estejam conectados e respondendo | Matriz de agentes e estados; plano de testes integrados; relatório de health-check | Inventário atualizado de agentes; credenciais e chaves válidas | Rodolfo
| 5. Reformulação de prompts | Melhorar desempenho e alinhamento dos agentes LLM | Versões revisadas dos prompts; histórico de testes A/B; guidelines de escrita | Logs de interação; métricas de qualidade atuais; acesso a ferramentas de prompt testing | Gustavo
| 6. Refatoração do agente final (avaliação/edição) | Consolidar etapa final de revisão do Horus com mais robustez | Arquitetura revisada do agente final; pacotes de testes unitários/integrados; documentação técnica | Input dos prompts revisados; diagnósticos dos testes de agentes; requisitos de validação | Rodolfo
| 7. Soluções de OCR | Padronizar captura e extração de dados de documentos físicos ou PDFs escaneados | Prova de conceito de OCR; pipeline documentado; matriz de qualidade de leitura | Acesso a amostras de documentos; integrações com armazenamento; avaliação de privacidade | Rodolfo

## 3. Cronograma Macro (Novembro/2025)
Datas e duração podem ser ajustadas após confirmação de disponibilidade das equipes. Sugerido início em **05/11/2025**.

| Semana (data referência) | Foco principal | Atividades-chave | Responsáveis sugeridos | Marcos / entregáveis |
| --- | --- | --- | --- | --- |
| Semana 1 (05-08 nov) | Planejamento e estruturas básicas | Levantar requisitos detalhados; validar insumos existentes; definir governança dos artefatos | Rodolfo | Draft do guia instrutivo (versão 0.1); inventário inicial de agentes |
| Semana 2 (10-14 nov) | Design e fundamentação de testes | Prototipar template DOCX; consolidar plano de laudos; preparar matriz de prompts atuais; mapear requisitos de OCR | Rodolfo (coord.) + Gustavo (prompts) | Template DOCX versão 0.8; estrutura do laudo; backlog de prompts priorizado; lista de requisitos OCR |
| Semana 3 (17-21 nov) | Execução de testes e ajustes de prompts | Rodar bateria de testes QA; iniciar ajustes de prompts com base nas métricas; health-check dos agentes; testar alternativas de OCR | Rodolfo (QA/agentes/OCR) + Gustavo (prompts) | Primeira rodada de laudos completos; relatório de conectividade dos agentes; resultados preliminares de OCR |
| Semana 4 (24-28 nov) | Refatoração e validação final | Implementar refatoração do agente avaliador; executar testes integrados; preparar documentação final; selecionar stack OCR para produção | Rodolfo | Agente final refatorado em staging; pacote de evidências para produção; decisão sobre stack OCR |
| Semana 5 (01-05 dez) | Consolidação e hand-off | Ajustes finais de doc; revisão cruzada; aprovação executiva | Rodolfo + Gustavo | Versão 1.0 do Plano + materiais anexos aprovados |

> **Observação:** caso as equipes optem por um ciclo menor, as semanas 4 e 5 podem ser condensadas em sprints de 7 dias, com marcos redefinidos.

## 4. Fluxo Técnico Detalhado por Frente

### 4.1 Planejamento com agente (preparação documental)
- **Responsável proposto:** Rodolfo.
- **Entradas necessárias:** checklists de dados obrigatórios, histórico de documentos validados, acesso ao Horus 2 em ambiente de homologação.
- **Atividades sugeridas:**
  1. Mapear jornada atual de preparação de documentos e identificar gaps.
  2. Construir guia instrutivo (texto + screenshots) com responsabilidades claras por etapa.
  3. Definir processo de versionamento e armazenamento (ex.: pasta central em SharePoint/Git).
  4. Criar checklist de qualidade a ser preenchido antes da ingestão no Horus.
- **Critérios de aceite:** guia revisado por Operações e Tech Lead; checklist testado em 1 documento real.
- **Outputs técnicos:** `Guia_Preparacao_Horus2.md`, `Checklist_Pre-Ingestao.xlsx`, matriz RACI simplificada.

### 4.2 Profissionalização do design DOCX
- **Responsável proposto:** Rodolfo.
- **Entradas necessárias:** identidade visual atualizada, exemplos de laudos anteriores, feedback de stakeholders clínicos.
- **Atividades sugeridas:**
  1. Auditoria dos documentos atuais para identificar inconsistências visuais.
  2. Definir estilos (títulos, destaques, tabelas, ícones) no DOCX master.
  3. Criar variantes para diferentes tipos de laudo, se necessário.
  4. Documentar orientações rápidas (incluindo exportação para PDF/HTML se aplicável).
  5. Ajustar a saída gerada pelo Horus para aplicar automaticamente o layout ideal (estilos, margens, cabeçalhos e rodapés) no DOCX final, com testes de compatibilidade.
- **Critérios de aceite:** template aprovado por Design e stakeholders; teste de compatibilidade em Windows/Mac.
- **Outputs técnicos:** `Template_Horus_Master.docx`, `Guia_Rapido_Template.pdf`, pacote de assets (logos, paleta de cores) e procedimento/macro de aplicação automática do layout no pipeline do Horus.

### 4.3 Laudos de testes completos
- **Responsável proposto:** Rodolfo.
- **Entradas necessárias:** suites de testes automatizados/manual, ambiente controlado, ferramenta de registro (ex.: TestRail, Notion, planilha).
- **Atividades sugeridas:**
  1. Definir cobertura mínima (funcionalidades críticas do Horus 2).
  2. Criar modelo de laudo com resumo executivo, métricas e anexos.
  3. Executar bateria de testes (automação + manual exploratória) registrando evidências.
- **Critérios de aceite:** laudo piloto com métricas claras; rastreabilidade das evidências; aprovação do QA Lead.
- **Outputs técnicos:** `Modelo_Laudo_Testes.docx`, pasta `Evidencias_Testes/`, script para gerar sumário automático (se viável).

### 4.4 Testes e verificação dos agentes
- **Responsável proposto:** Rodolfo.
- **Entradas necessárias:** lista completa de agentes, endpoints/configs, ferramentas de monitoramento.
- **Atividades sugeridas:**
  1. Atualizar inventário dos agentes com status esperado, credenciais e owners.
  2. Construir plano de testes integrados (latência, disponibilidade, respostas padrão).
  3. Monitorar logs e alertas; criar rotinas de health-check automatizadas.
- **Critérios de aceite:** matriz de agentes atualizada, relatório de health-check com status verde/amarelo/vermelho, alertas configurados.
- **Outputs técnicos:** `Matriz_Agentes.xlsx`, script `healthcheck_agents.py`, relatório `Healthcheck_Semanal.md`.

### 4.5 Reformulação de prompts dos agentes
- **Responsável proposto:** Gustavo.
- **Entradas necessárias:** prompts atuais, métricas de sucesso (CSAT, tempo de resposta, acurácia), ferramentas de experimentação.
- **Atividades sugeridas:**
  1. Priorizar agentes com maior impacto ou maior taxa de erro.
  2. Definir hipóteses de melhoria e elaborar versões alternativas dos prompts.
  3. Testar A/B (staging) medindo KPIs; registrar resultados.
  4. Documentar guidelines para manutenção contínua.
- **Critérios de aceite:** aumento de KPI acordado (ex.: +10% acurácia); documentação das versões aprovadas.
- **Outputs técnicos:** `Prompts_Revisados/`, relatório `Resultados_AB.md`, guideline `Styleguide_Prompts.md`.

### 4.6 Refatoração do agente final (avaliador/editor)
- **Responsável proposto:** Rodolfo.
- **Entradas necessárias:** arquitetura atual do agente, requisitos do fluxo revisado, resultados dos testes e prompts atualizados.
- **Atividades sugeridas:**
  1. Revisar responsabilidades do agente (pipeline de avaliação, edição, aprovação).
  2. Redesenhar arquitetura (diagrama + modularização do código) priorizando observabilidade.
  3. Implementar testes unitários/integrados cobrindo cenários críticos.
  4. Validar em staging com documentos reais e regressão completa.
- **Critérios de aceite:** cobertura mínima de testes acordada, métricas de performance dentro do SLA, aprovação conjunta de Tech Lead e QA.
- **Outputs técnicos:** `architecture/agent_final_v2.drawio`, `tests/test_agent_final.py`, release notes.

### 4.7 Soluções de OCR
- **Responsável proposto:** Rodolfo.
- **Entradas necessárias:** amostras de documentos escaneados (PDF/PNG), requisitos de privacidade/compliance, infraestrutura de armazenamento.
- **Atividades sugeridas:**
  1. Levantar casos de uso e volumes estimados para definir métricas de acurácia e SLA.
  2. Comparar provedores/ferramentas (AWS Textract, Google Vision, Azure Form Recognizer, Tesseract customizado, entre outros) considerando custo, segurança e facilidade de integração.
  3. Conduzir prova de conceito com documentos críticos, medindo taxa de reconhecimento e erros por campo.
  4. Definir pipeline de integração com o Horus (orquestração, pós-processamento, armazenamento), incluindo rotinas de fallback manual e monitoramento.
- **Critérios de aceite:** taxa de acurácia mínima acordada (ex.: >95% em campos críticos), latência dentro do SLA, política de armazenamento e descarte aprovada.
- **Outputs técnicos:** matriz comparativa de OCR, `PoC_OCR_Report.md`, documentação `ocr_pipeline.md` (ou script equivalente) e plano de rollout.

## 5. Dependências Cruzadas e Riscos
- **Sequenciamento:** prompts revisados (frente 5) alimentam a refatoração do agente final (frente 6). Laudos de testes (frente 3) dependem do inventário de agentes e health-check (frente 4). Soluções de OCR (frente 7) devem alinhar requisitos com o design DOCX (frente 2) e com o planejamento documental (frente 1).
- **Acessos:** habilitar credenciais e ambientes antes do início das semanas 2 e 3 para evitar bloqueios.
- **Ferramentas compartilhadas:** repositório de templates, base de evidências e scripts devem ter donos claros para evitar conflitos.
- **Riscos principais:** indisponibilidade de ambiente de QA, atraso no fornecimento de branding, falta de métricas históricas para avaliar melhoria de prompts, acurácia insuficiente das soluções de OCR.
- **Mitigações sugeridas:** janela dedicada para estabilizar QA, plano B de identidade visual mínima, definição prévia de métricas substitutas, rodada extra de validação manual em OCR e monitoramento contínuo.

## 6. Itens para Debate rápido
- Ajustar ou confirmar responsáveis sugeridos por frente.
- Confirmar se o cronograma quinzenal/semanal atende a capacidade das equipes.
- Validar ferramentas preferenciais (Notion, Confluence, Git) para versionamento e registro.
- Alinhar expectativa de formato final dos laudos (DOCX, PDF, dashboard).
- Revisar se há frentes adicionais (ex.: treinamento de equipe, governança de dados) a incluir.
- Decidir stack OCR e como monitorar qualidade/acurácia ao longo do tempo.

## 7. Próximos Passos Imediatos
- Reunião rápida (30 min) com líderes das frentes para validar prazos e owners.
- Consolidar feedback no presente documento e publicar versão 0.2.
- Definir plano de comunicação (cadência de checkpoints, canal oficial).
- Criar espaço compartilhado (ex.: pasta `Horus_2/Planejamento`) para anexar templates e evidências.
- Agendar prova de conceito de OCR e definir responsáveis por monitorar métricas de acurácia e custos.

---

_Rascunho preparado em 05/11/2025. Favor registrar comentários diretamente neste documento ou via canal #horus-planejamento._

