"""
Script de Busca Inteligente PubMed para Laudos Periciais Brasileiros.

CARACTERÍSTICAS:
- Busca contextual baseada em CID + sequelas + profissão
- Priorização de fontes brasileiras (+30% score)
- Tradução automática PT-BR (títulos e resumos)
- Ranqueamento por relevância (0-100)
- Formatação ABNT 2023 automática
- Cache de 15 minutos para performance
- Filtros: últimos 15 anos, humanos, meta-análises prioritárias

AUTOR: Hórus Super Agentes + Claude Code Skill
DATA: 29/10/2025
"""

import os
import json
import re
import time
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path

try:
    import requests
    from deep_translator import GoogleTranslator
except ImportError:
    print("⚠️  Dependências faltando. Instale com:")
    print("pip install requests deep-translator")
    raise

# Configurações
PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
CACHE_DIR = Path(__file__).parent / ".cache"
CACHE_DURATION = timedelta(minutes=15)
TIMEOUT = int(os.getenv("PUBMED_TIMEOUT", "10"))
DISABLE_TRANSLATION = os.getenv("DISABLE_TRANSLATION", "0") == "1"

# Criar diretório de cache
CACHE_DIR.mkdir(exist_ok=True)


class PubMedSmartSearch:
    """Busca inteligente PubMed com ranqueamento e tradução."""

    def __init__(self):
        self.translator = None if DISABLE_TRANSLATION else GoogleTranslator(source='en', target='pt')
        self.cache_file = CACHE_DIR / "search_cache.json"
        self.cache = self._load_cache()

    def _load_cache(self) -> Dict:
        """Carrega cache de buscas recentes."""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache = json.load(f)
                    # Limpar entradas expiradas
                    now = datetime.now()
                    cache = {
                        k: v for k, v in cache.items()
                        if datetime.fromisoformat(v['timestamp']) > now - CACHE_DURATION
                    }
                    return cache
            except:
                return {}
        return {}

    def _save_cache(self):
        """Salva cache no disco."""
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=2)

    def _get_cache_key(self, **kwargs) -> str:
        """Gera chave única para cache baseada nos parâmetros."""
        params_str = json.dumps(kwargs, sort_keys=True)
        return f"{hash(params_str)}"

    def _translate_text(self, text: str, max_length: int = 500) -> str:
        """Traduz texto inglês para português."""
        if DISABLE_TRANSLATION or not self.translator:
            return text

        try:
            # Limitar tamanho para evitar timeout
            text_truncated = text[:max_length] if len(text) > max_length else text
            translated = self.translator.translate(text_truncated)
            return translated
        except Exception as e:
            print(f"⚠️  Erro ao traduzir: {e}")
            return text  # Fallback: retorna original

    def search_by_medical_context(
        self,
        cid: str,
        sequelas: List[str],
        profissao: Optional[str] = None,
        limit: int = 3
    ) -> List[Dict]:
        """
        Busca PMIDs relevantes baseado no contexto médico do laudo.

        Args:
            cid: Código CID (ex: "S92", "M79")
            sequelas: Lista de sequelas (ex: ["dor ao esforço", "limitação movimento"])
            profissao: Profissão do periciando (ex: "lavrador", "pedreiro")
            limit: Número máximo de PMIDs a retornar (default: 3)

        Returns:
            Lista de dicionários com PMIDs ranqueados e formatados
        """
        # Verificar cache
        cache_key = self._get_cache_key(cid=cid, sequelas=sequelas, profissao=profissao)
        if cache_key in self.cache:
            print("✅ Resultados recuperados do cache")
            return self.cache[cache_key]['results'][:limit]

        print(f"🔍 Buscando PMIDs para CID {cid}...")

        # 1. Construir query PubMed
        query = self._build_pubmed_query(cid, sequelas, profissao)
        print(f"📝 Query: {query}")

        # 2. Buscar PMIDs
        pmids = self._search_pubmed(query, max_results=10)
        if not pmids:
            print("❌ Nenhum resultado encontrado")
            return []

        print(f"📊 {len(pmids)} PMIDs encontrados, processando...")

        # 3. Obter detalhes de cada PMID
        articles = []
        for pmid in pmids:
            article = self._fetch_article_details(pmid)
            if article:
                articles.append(article)
            time.sleep(0.35)  # Rate limit: ~3 req/s

        # 4. Ranquear por relevância
        scored_articles = self._rank_articles(articles, cid, sequelas, profissao)

        # 5. Formatar top N
        formatted_results = []
        for article in scored_articles[:limit]:
            formatted = self._format_article_abnt(article)
            formatted_results.append(formatted)

        # 6. Salvar no cache
        self.cache[cache_key] = {
            'timestamp': datetime.now().isoformat(),
            'results': formatted_results
        }
        self._save_cache()

        return formatted_results

    def _build_pubmed_query(
        self,
        cid: str,
        sequelas: List[str],
        profissao: Optional[str]
    ) -> str:
        """Constrói query PubMed otimizada."""
        # Carregar mapeamento CID → MeSH
        cid_mapping_file = Path(__file__).parent.parent / "reference" / "cid-mesh-keywords-pt.json"
        if cid_mapping_file.exists():
            with open(cid_mapping_file, 'r', encoding='utf-8') as f:
                cid_mapping = json.load(f)
                mesh_terms = cid_mapping.get(cid, {}).get("mesh_terms", [])
        else:
            mesh_terms = []

        query_parts = []

        # 1. Termos MeSH do CID
        if mesh_terms:
            mesh_query = " OR ".join([f'"{term}"[MeSH]' for term in mesh_terms])
            query_parts.append(f"({mesh_query})")

        # 2. Keywords das sequelas (traduzir para inglês)
        sequela_keywords = []
        for sequela in sequelas[:3]:  # Máximo 3 sequelas
            # Keywords comuns
            keywords_map = {
                "dor": "pain",
                "limitação": "limitation OR disability",
                "movimento": "movement OR motion",
                "força": "strength OR weakness",
                "marcha": "gait OR walking",
                "deambulação": "ambulation OR walking",
                "esforço": "exertion OR effort",
                "carga": "load OR weight bearing",
                "cicatriz": "scar",
                "placa": "plate",
                "pino": "screw OR pin",
                "fratura": "fracture"
            }

            for pt_term, en_term in keywords_map.items():
                if pt_term in sequela.lower():
                    sequela_keywords.append(en_term)

        if sequela_keywords:
            sequela_query = " OR ".join(sequela_keywords)
            query_parts.append(f"({sequela_query})")

        # 3. Profissão → termos ocupacionais
        if profissao:
            prof_map = {
                "lavrador": "agricultural worker OR farmer OR rural worker",
                "pedreiro": "construction worker OR mason",
                "motorista": "driver OR professional driver",
                "mecânico": "mechanic",
                "operário": "manual worker OR laborer",
                "empregada doméstica": "domestic worker OR housekeeper",
                "comerciante": "salesperson OR merchant"
            }
            prof_terms = prof_map.get(profissao.lower(), "worker OR occupation")
            query_parts.append(f"({prof_terms})")

        # 4. Filtros obrigatórios
        filters = [
            "humans[MeSH Terms]",
            "last 15 years[PDat]",
            # Priorizar estudos de impacto funcional/prognóstico
            "(functional outcome OR disability assessment OR permanent impairment OR long-term OR prognosis)",
            # Tipos de estudo prioritários
            "(meta-analysis[PT] OR systematic review[PT] OR guideline[PT] OR clinical trial[PT] OR cohort[PT])"
        ]

        # Combinar tudo
        all_parts = query_parts + filters
        final_query = " AND ".join(all_parts)

        return final_query

    def _search_pubmed(self, query: str, max_results: int = 10) -> List[str]:
        """Executa busca no PubMed e retorna lista de PMIDs."""
        url = f"{PUBMED_BASE_URL}/esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "json",
            "sort": "relevance"
        }

        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            data = response.json()

            pmids = data.get("esearchresult", {}).get("idlist", [])
            return pmids

        except requests.exceptions.RequestException as e:
            print(f"❌ Erro na busca PubMed: {e}")
            return []

    def _fetch_article_details(self, pmid: str) -> Optional[Dict]:
        """Busca detalhes completos de um artigo."""
        url = f"{PUBMED_BASE_URL}/esummary.fcgi"
        params = {
            "db": "pubmed",
            "id": pmid,
            "retmode": "json"
        }

        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            data = response.json()

            article_data = data.get("result", {}).get(pmid, {})
            if not article_data or "error" in article_data:
                return None

            # Extrair informações relevantes
            title = article_data.get("title", "")
            authors = article_data.get("authors", [])
            journal = article_data.get("fulljournalname", "")
            pub_date = article_data.get("pubdate", "")
            volume = article_data.get("volume", "")
            issue = article_data.get("issue", "")
            pages = article_data.get("pages", "")

            # Buscar abstract (requer chamada adicional)
            abstract = self._fetch_abstract(pmid)

            # Extrair ano
            year_match = re.search(r'\d{4}', pub_date)
            year = year_match.group() if year_match else ""

            # Detectar se é fonte brasileira
            is_brazilian = self._is_brazilian_source(authors, journal)

            # Detectar tipo de estudo
            pub_types = article_data.get("pubtype", [])
            study_type = self._classify_study_type(pub_types)

            return {
                "pmid": pmid,
                "title": title,
                "title_pt": self._translate_text(title) if title else "",
                "authors": authors,
                "first_author": authors[0]["name"] if authors else "Autor Desconhecido",
                "journal": journal,
                "year": year,
                "volume": volume,
                "issue": issue,
                "pages": pages,
                "abstract": abstract,
                "abstract_pt": self._translate_text(abstract[:500]) if abstract else "",
                "is_brazilian": is_brazilian,
                "study_type": study_type,
                "pub_types": pub_types
            }

        except Exception as e:
            print(f"⚠️  Erro ao buscar detalhes do PMID {pmid}: {e}")
            return None

    def _fetch_abstract(self, pmid: str) -> str:
        """Busca abstract do artigo."""
        url = f"{PUBMED_BASE_URL}/efetch.fcgi"
        params = {
            "db": "pubmed",
            "id": pmid,
            "retmode": "xml"
        }

        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()

            # Parse simples do XML para extrair abstract
            abstract_match = re.search(r'<AbstractText[^>]*>(.*?)</AbstractText>', response.text, re.DOTALL)
            if abstract_match:
                abstract = abstract_match.group(1)
                # Remover tags HTML
                abstract = re.sub(r'<[^>]+>', '', abstract)
                return abstract.strip()

        except:
            pass

        return ""

    def _is_brazilian_source(self, authors: List[Dict], journal: str) -> bool:
        """Detecta se é fonte brasileira."""
        # Check 1: Journal brasileiro
        brazilian_journals = [
            "acta ortop", "revista brasil", "acta fisiatr", "einstein",
            "são paulo med", "scielo", "rbme"
        ]
        for bj in brazilian_journals:
            if bj in journal.lower():
                return True

        # Check 2: Autores com afiliação brasileira
        for author in authors:
            affiliation = author.get("affiliation", "")
            if "brazil" in affiliation.lower() or "brasil" in affiliation.lower():
                return True

        return False

    def _classify_study_type(self, pub_types: List[str]) -> str:
        """Classifica tipo de estudo."""
        pub_types_lower = [pt.lower() for pt in pub_types]

        if "meta-analysis" in pub_types_lower:
            return "meta-analysis"
        elif "systematic review" in pub_types_lower:
            return "systematic-review"
        elif "guideline" in pub_types_lower or "practice guideline" in pub_types_lower:
            return "guideline"
        elif "randomized controlled trial" in pub_types_lower:
            return "rct"
        elif "clinical trial" in pub_types_lower:
            return "clinical-trial"
        elif "cohort" in pub_types_lower:
            return "cohort"
        elif "case-control" in pub_types_lower:
            return "case-control"
        elif "case reports" in pub_types_lower:
            return "case-report"
        else:
            return "observational"

    def _rank_articles(
        self,
        articles: List[Dict],
        cid: str,
        sequelas: List[str],
        profissao: Optional[str]
    ) -> List[Dict]:
        """Ranqueia artigos por relevância (0-100)."""
        for article in articles:
            score = 0

            # 1. Fonte brasileira (+30)
            if article["is_brazilian"]:
                score += 30

            # 2. Tipo de estudo
            study_score_map = {
                "meta-analysis": 15,
                "systematic-review": 14,
                "guideline": 12,
                "rct": 10,
                "clinical-trial": 8,
                "cohort": 8,
                "case-control": 5,
                "case-report": 2,
                "observational": 4
            }
            score += study_score_map.get(article["study_type"], 0)

            # 3. Atualidade
            try:
                year = int(article["year"])
                current_year = datetime.now().year
                years_ago = current_year - year

                if years_ago <= 3:
                    score += 10
                elif years_ago <= 7:
                    score += 7
                elif years_ago <= 15:
                    score += 3
            except:
                score += 1

            # 4. Match de keywords no título/abstract
            text_to_search = (article["title"] + " " + article.get("abstract", "")).lower()

            # CID keywords
            cid_keywords = self._get_cid_keywords(cid)
            for keyword in cid_keywords:
                if keyword.lower() in text_to_search:
                    score += 5

            # Sequelas keywords
            for sequela in sequelas:
                sequela_words = sequela.lower().split()
                for word in sequela_words:
                    if len(word) > 3 and word in text_to_search:
                        score += 3

            # Profissão keywords
            if profissao:
                prof_keywords = ["worker", "occupation", "labor", "employment", profissao.lower()]
                for keyword in prof_keywords:
                    if keyword in text_to_search:
                        score += 5
                        break

            # 5. Keywords de prognóstico/impacto funcional
            prognosis_keywords = [
                "permanent", "disability", "functional outcome", "long-term",
                "impairment", "prognosis", "capacity", "limitation"
            ]
            for keyword in prognosis_keywords:
                if keyword in text_to_search:
                    score += 4

            article["relevance_score"] = min(score, 100)  # Cap em 100

        # Ordenar por score decrescente
        articles.sort(key=lambda x: x["relevance_score"], reverse=True)

        return articles

    def _get_cid_keywords(self, cid: str) -> List[str]:
        """Retorna keywords relacionadas ao CID."""
        # Mapeamento simplificado (expandir conforme necessário)
        cid_keywords_map = {
            "S92": ["foot", "fracture", "calcaneus", "metatarsal"],
            "S82": ["tibia", "fibula", "leg", "fracture"],
            "S72": ["femur", "hip", "fracture"],
            "S42": ["humerus", "shoulder", "fracture"],
            "M79": ["pain", "soft tissue", "musculoskeletal"],
            "M51": ["disc", "herniation", "spine", "back"],
        }

        return cid_keywords_map.get(cid, [])

    def _format_article_abnt(self, article: Dict) -> Dict:
        """Formata artigo no padrão ABNT 2023."""
        # Autores (até 3, depois et al.)
        authors = article["authors"][:3]
        if len(article["authors"]) > 3:
            author_str = f"{authors[0]['name']} et al."
        else:
            author_str = "; ".join([a["name"] for a in authors])

        # Formatação ABNT: SOBRENOME, N. et al.
        author_formatted = author_str.upper()

        # Referência completa
        ref = f"{author_formatted} "

        # Título traduzido (prioridade) ou original
        title = article["title_pt"] if article["title_pt"] else article["title"]
        ref += f"{title}. "

        # Journal
        ref += f"{article['journal']}, "

        # Volume, issue, páginas
        if article["volume"]:
            ref += f"v. {article['volume']}, "
        if article["issue"]:
            ref += f"n. {article['issue']}, "
        if article["pages"]:
            ref += f"p. {article['pages']}, "

        # Ano
        ref += f"{article['year']}. "

        # PMID
        ref += f"PMID: {article['pmid']}."

        # Classificação de estrelas
        score = article["relevance_score"]
        if score >= 90:
            stars = "⭐⭐⭐⭐⭐"
            priority = "PRIORIDADE MÁXIMA"
        elif score >= 75:
            stars = "⭐⭐⭐⭐☆"
            priority = "Alta Relevância"
        elif score >= 60:
            stars = "⭐⭐⭐☆☆"
            priority = "Média Relevância"
        else:
            stars = "⭐⭐☆☆☆"
            priority = "Baixa Relevância"

        return {
            "pmid": article["pmid"],
            "referencia_abnt": ref.strip(),
            "titulo_original": article["title"],
            "titulo_pt": article["title_pt"],
            "resumo_pt": article["abstract_pt"],
            "ano": article["year"],
            "is_brazilian": article["is_brazilian"],
            "study_type": article["study_type"],
            "relevance_score": score,
            "stars": stars,
            "priority": priority
        }

    def suggest_valid_alternatives(
        self,
        pmids_invalidos: List[str],
        cid: str,
        contexto: str
    ) -> str:
        """Sugere PMIDs válidos para substituir inválidos."""
        # Extrair keywords do contexto
        keywords = self._extract_keywords_from_text(contexto)

        # Buscar alternativas
        query = f"({keywords}) AND {cid} AND humans[MeSH] AND last 15 years[PDat]"
        pmids = self._search_pubmed(query, max_results=3)

        if not pmids:
            return "❌ Não foram encontradas alternativas válidas. Revise manualmente."

        suggestions = []
        for pmid in pmids:
            article = self._fetch_article_details(pmid)
            if article:
                formatted = self._format_article_abnt(article)
                suggestions.append(
                    f"\n💡 PMID: {pmid} (Score: {formatted['relevance_score']}/100)\n"
                    f"{formatted['referencia_abnt']}\n"
                    f"Título (PT): {formatted['titulo_pt']}\n"
                )

        return "".join(suggestions) if suggestions else "❌ Nenhuma alternativa encontrada"

    def _extract_keywords_from_text(self, text: str, max_keywords: int = 5) -> str:
        """Extrai keywords principais do texto."""
        # Lista de stop words
        stop_words = {"o", "a", "de", "do", "da", "em", "para", "com", "por", "que", "e"}

        # Tokenizar e filtrar
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [w for w in words if len(w) > 4 and w not in stop_words]

        # Contar frequências
        word_freq = {}
        for word in keywords:
            word_freq[word] = word_freq.get(word, 0) + 1

        # Pegar top N
        top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:max_keywords]

        return " OR ".join([k[0] for k in top_keywords])


# Funções de conveniência (wrappers)
def suggest_relevant_pmids(cid: str, sequelas: List[str], profissao: str, limit: int = 3) -> List[Dict]:
    """Wrapper para busca contextual."""
    searcher = PubMedSmartSearch()
    return searcher.search_by_medical_context(cid, sequelas, profissao, limit)


def suggest_valid_alternatives(pmids_invalidos: List[str], cid: str, contexto: str) -> str:
    """Wrapper para sugestão de alternativas."""
    searcher = PubMedSmartSearch()
    return searcher.suggest_valid_alternatives(pmids_invalidos, cid, contexto)


# CLI para testes
if __name__ == "__main__":
    import sys

    if "--test" in sys.argv:
        print("🧪 Testando busca inteligente PubMed...\n")

        # Teste 1: Busca contextual
        print("📋 TESTE 1: Busca por CID S92 (Fratura de pé) + Lavrador")
        results = suggest_relevant_pmids(
            cid="S92",
            sequelas=["dor ao esforço", "limitação deambulação"],
            profissao="lavrador",
            limit=2
        )

        if results:
            print(f"✅ {len(results)} PMIDs encontrados:\n")
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['stars']} PMID: {result['pmid']}")
                print(f"   {result['referencia_abnt'][:100]}...")
                print(f"   Score: {result['relevance_score']}/100")
                print(f"   Brasileiro: {'Sim' if result['is_brazilian'] else 'Não'}\n")
        else:
            print("❌ Nenhum resultado encontrado\n")

        # Teste 2: Sugestão de alternativa
        print("\n📋 TESTE 2: Sugerir alternativa para PMID inválido")
        suggestion = suggest_valid_alternatives(
            pmids_invalidos=["99999999"],
            cid="S92",
            contexto="fratura de pé com placa e pino, dor ao esforço, lavrador"
        )
        print(suggestion)

        print("\n✅ Testes concluídos!")

    else:
        print("Uso: python smart_pubmed_search.py --test")
