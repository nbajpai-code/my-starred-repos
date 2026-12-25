"""Unit tests for scripts.paper_ranker."""

import pytest

from scripts.paper_ranker import PaperItem, rank_papers


def test_rank_papers_orders_by_tfidf_relevance() -> None:
    papers = [
        PaperItem("2601.0001", "Agentic SOC Triage with Graph Reasoning", "Multi-agent security operations and OCSF alerts."),
        PaperItem("2601.0002", "Classical Sorting Algorithms", "Quicksort and mergesort complexity analysis."),
        PaperItem("2601.0003", "LLM Agents for Cloud Security", "Autonomous cloud security agents."),
    ]
    ranked = rank_papers(papers, ["agentic", "security", "ocsf"], top_k=2)
    assert len(ranked) == 2
    assert ranked[0].arxiv_id == "2601.0001"
    assert "ocsf" in ranked[0].matched_terms
    assert ranked[0].relevance_score > ranked[1].relevance_score


def test_rank_papers_validation() -> None:
    assert rank_papers([], ["llm"]) == []
    with pytest.raises(ValueError):
        rank_papers([], ["llm"], top_k=0)
