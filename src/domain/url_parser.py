from urllib.parse import urlparse


def parse_github_url(url: str) -> tuple[str, str]:
    if not url or not url.strip():
        raise ValueError("Please enter a GitHub repository URL.")

    parsed = urlparse(url.strip())

    if parsed.netloc.lower() != "github.com":
        raise ValueError("Only github.com repository URLs are supported.")

    parts = [part for part in parsed.path.strip("/").split("/") if part]

    if len(parts) < 2:
        raise ValueError("The URL must look like https://github.com/owner/repo.")

    owner = parts[0]
    repo = parts[1].replace(".git", "")

    unsupported_paths = {"issues", "pulls", "pull", "tree", "blob", "actions"}
    if owner in unsupported_paths or repo in unsupported_paths:
        raise ValueError("Please provide the main repository URL, not an issue, pull request, branch, or file URL.")

    return owner, repo
