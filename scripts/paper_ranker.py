"""Offline TF-IDF / keyword relevance ranker and reading-queue builder for ArXiv papers."""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass
from typing import Dict, List, Sequence

_TOKEN_RE = re.compile(r"[a-z0-9]{2,}")


@dataclass(frozen=True)
class PaperItem:
    """Lightweight ArXiv paper metadata record."""

    arxiv_id: str
    title: str
    abstract: str
    category: str = "cs.AI"


@dataclass(frozen=True)
class RankedPaper:
    """Paper scored against user focus keywords with TF-IDF relevance."""

    arxiv_id: str
    title: str
    category: str
    relevance_score: float
    matched_terms: List[str]

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def _tokenize(text: str) -> List[str]:
    return _TOKEN_RE.findall(text.lower())


def rank_papers(
    papers: Sequence[PaperItem],
    query_terms: Sequence[str],
    top_k: int = 10,
) -> List[RankedPaper]:
    """Rank papers by smoothed TF-IDF relevance against query_terms."""
    if top_k <= 0:
        raise ValueError("top_k must be positive.")
    terms = sorted(set(t.strip().lower() for t in query_terms if t.strip()))
    if not terms or not papers:
        return []

    docs_tokens = [_tokenize(f"{p.title} {p.title} {p.abstract}") for p in papers]
    n_docs = len(papers)
    doc_freq: Dict[str, int] = {
        term: sum(1 for toks in docs_tokens if term in toks) for term in terms
    }

    scored: List[RankedPaper] = []
    for paper, toks in zip(papers, docs_tokens):
        total = max(len(toks), 1)
        score = 0.0
        matched: List[str] = []
        for term in terms:
            tf = toks.count(term)
            if tf > 0:
                matched.append(term)
                idf = math.log((n_docs + 1.0) / (doc_freq[term] + 1.0)) + 1.0
                score += (tf / total) * idf
        scored.append(
            RankedPaper(
                arxiv_id=paper.arxiv_id,
                title=paper.title,
                category=paper.category,
                relevance_score=round(score, 4),
                matched_terms=matched,
            )
        )

    scored.sort(key=lambda r: (-r.relevance_score, r.arxiv_id))
    return scored[:top_k]
