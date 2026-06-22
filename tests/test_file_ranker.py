from src.domain.file_ranker import rank_files


def test_ranker_prefers_readme_and_manifest():
    tree = [
        {"path": "README.md", "type": "blob"},
        {"path": "package.json", "type": "blob"},
        {"path": "src/app.py", "type": "blob"},
        {"path": "package-lock.json", "type": "blob"},
    ]

    ranked = rank_files(tree, max_files=3)
    paths = [item.path for item in ranked]

    assert "README.md" in paths
    assert "package.json" in paths
    assert "package-lock.json" not in paths
