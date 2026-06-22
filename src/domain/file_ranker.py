from dataclasses import dataclass
from pathlib import PurePosixPath


IMPORTANT_FILENAMES = {
    "readme.md": 100,
    "package.json": 90,
    "requirements.txt": 90,
    "pyproject.toml": 90,
    "pom.xml": 85,
    "build.gradle": 85,
    "dockerfile": 80,
    "compose.yaml": 75,
    "docker-compose.yml": 75,
    "main.py": 80,
    "app.py": 80,
    "server.js": 80,
    "index.js": 75,
    "index.ts": 75,
    "main.java": 75,
    "application.yml": 65,
    "application.properties": 65,
}

IMPORTANT_EXTENSIONS = {
    ".py": 40,
    ".js": 40,
    ".ts": 40,
    ".tsx": 40,
    ".jsx": 40,
    ".java": 40,
    ".go": 40,
    ".rs": 40,
    ".md": 35,
    ".toml": 35,
    ".yml": 30,
    ".yaml": 30,
    ".json": 30,
}

DEPRIORITIZE_PATTERNS = [
    "node_modules/",
    "dist/",
    "build/",
    "target/",
    "vendor/",
    ".git/",
    "coverage/",
    "__pycache__/",
]

DEPRIORITIZE_FILENAMES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "poetry.lock",
    "pipfile.lock",
}


@dataclass
class RankedFile:
    path: str
    score: int
    reason: str


def rank_files(tree_items: list[dict], max_files: int = 10) -> list[RankedFile]:
    ranked = []

    for item in tree_items:
        path = item.get("path", "")
        item_type = item.get("type", "")

        if item_type != "blob":
            continue

        lower_path = path.lower()
        name = PurePosixPath(path).name.lower()
        suffix = PurePosixPath(path).suffix.lower()

        if any(pattern in lower_path for pattern in DEPRIORITIZE_PATTERNS):
            continue

        if name in DEPRIORITIZE_FILENAMES:
            continue

        score = 0
        reasons = []

        if name in IMPORTANT_FILENAMES:
            score += IMPORTANT_FILENAMES[name]
            reasons.append("important project or setup file")

        if suffix in IMPORTANT_EXTENSIONS:
            score += IMPORTANT_EXTENSIONS[suffix]
            reasons.append("useful source or config file type")

        depth = path.count("/")
        if depth == 0:
            score += 30
            reasons.append("near repository root")
        elif depth == 1:
            score += 15
            reasons.append("close to repository root")

        if ".github/workflows/" in lower_path:
            score += 35
            reasons.append("CI workflow file")

        if "test" in lower_path or "spec" in lower_path:
            score -= 20

        if score > 0:
            ranked.append(
                RankedFile(
                    path=path,
                    score=score,
                    reason=", ".join(reasons) or "potentially informative file"
                )
            )

    ranked.sort(key=lambda x: x.score, reverse=True)
    return ranked[:max_files]
