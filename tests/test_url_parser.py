import pytest

from src.domain.url_parser import parse_github_url


def test_valid_github_url():
    owner, repo = parse_github_url("https://github.com/streamlit/streamlit")
    assert owner == "streamlit"
    assert repo == "streamlit"


def test_valid_github_url_with_git_suffix():
    owner, repo = parse_github_url("https://github.com/openai/openai-python.git")
    assert owner == "openai"
    assert repo == "openai-python"


def test_reject_empty_url():
    with pytest.raises(ValueError):
        parse_github_url("")


def test_reject_non_github_url():
    with pytest.raises(ValueError):
        parse_github_url("https://gitlab.com/group/repo")
