"""Unit tests for scripts.star_analytics."""

from pathlib import Path

from scripts.star_analytics import analyze_catalog_files, extract_github_repos


def test_extract_github_repos_normalizes_urls() -> None:
    md = (
        "- [Repo A](https://github.com/openai/openai-python)\n"
        "- [Repo B](https://github.com/google-deepmind/alphafold.git).\n"
    )
    assert extract_github_repos(md) == ["openai/openai-python", "google-deepmind/alphafold"]


def test_analyze_catalog_files_counts_duplicates(tmp_path: Path) -> None:
    f1 = tmp_path / "AI_ML.md"
    f2 = tmp_path / "CLOUD.md"
    f1.write_text("[a](https://github.com/org/one) [b](https://github.com/org/two)", encoding="utf-8")
    f2.write_text("[a](https://github.com/org/one)", encoding="utf-8")

    report = analyze_catalog_files([f1, f2])
    assert report.files_scanned == 2
    assert report.total_github_links == 3
    assert report.unique_github_repos == 2
    assert report.duplicate_repo_mentions == 1
    assert len(report.digest_sha256) == 64


def test_analyze_repo_real_starred_index() -> None:
    root = Path(__file__).resolve().parents[1]
    report = analyze_catalog_files([root / "STARRED-INDEX.md"])
    assert report.unique_github_repos > 100
