import json
import time

from src.domain.file_ranker import rank_files
from src.prompts.templates import (
    README_SYSTEM_PROMPT,
    README_USER_TEMPLATE,
    FILE_SYSTEM_PROMPT,
    FILE_USER_TEMPLATE,
    FINAL_SYSTEM_PROMPT,
    FINAL_USER_TEMPLATE,
)


def make_tree_preview(tree_items: list[dict], max_items: int = 80) -> str:
    lines = []
    for item in tree_items[:max_items]:
        path = item.get("path", "")
        item_type = item.get("type", "")
        if path:
            icon = "📁" if item_type == "tree" else "📄"
            lines.append(f"{icon} {path}")

    if len(tree_items) > max_items:
        lines.append(f"... and {len(tree_items) - max_items} more items")

    return "\n".join(lines)


def analyze_repository(owner: str, repo: str, github, llm, cache: dict) -> dict:
    cache_key = f"{owner}/{repo}"

    if cache_key in cache:
        return cache[cache_key]

    started = time.time()

    metadata = github.get_repo_metadata(owner, repo)
    languages = github.get_languages(owner, repo)
    default_branch = metadata.get("default_branch") or "main"

    readme = github.get_readme(owner, repo)
    tree_items = github.get_tree(owner, repo, default_branch)
    tree_preview = make_tree_preview(tree_items)

    if readme:
        readme_summary = llm.complete(
            README_SYSTEM_PROMPT,
            README_USER_TEMPLATE.format(readme=readme[:16000])
        )
    else:
        readme_summary = "No README was found. The final analysis should mention that documentation evidence is limited."

    ranked_files = rank_files(tree_items, max_files=10)

    file_summaries = []
    selected_files = []

    for ranked in ranked_files:
        content = github.get_file_content(owner, repo, ranked.path)
        if not content:
            continue

        summary = llm.complete(
            FILE_SYSTEM_PROMPT,
            FILE_USER_TEMPLATE.format(path=ranked.path, content=content)
        )

        file_summaries.append(
            {
                "path": ranked.path,
                "summary": summary,
                "reason": ranked.reason,
                "score": ranked.score,
            }
        )

        selected_files.append(
            {
                "path": ranked.path,
                "reason": ranked.reason,
                "score": ranked.score,
            }
        )

        if len(file_summaries) >= 10:
            break

    final_explanation = llm.complete(
        FINAL_SYSTEM_PROMPT,
        FINAL_USER_TEMPLATE.format(
            metadata=json.dumps(metadata, indent=2),
            languages=json.dumps(languages, indent=2),
            readme_summary=readme_summary,
            tree_preview=tree_preview,
            file_summaries=json.dumps(file_summaries, indent=2),
        )
    )

    result = {
        "metadata": metadata,
        "languages": languages,
        "readme_summary": readme_summary,
        "selected_files": selected_files,
        "tree_preview": tree_preview,
        "final_explanation": final_explanation,
        "duration_seconds": round(time.time() - started, 2),
    }

    cache[cache_key] = result
    return result
