import base64
import requests


class GitHubClient:
    def __init__(self, token: str | None = None):
        self.base_url = "https://api.github.com"
        self.session = requests.Session()

        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-repo-explainer"
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.session.headers.update(headers)

    def _get(self, url: str) -> dict:
        response = self.session.get(url, timeout=20)

        if response.status_code == 404:
            raise ValueError("Repository or file not found. It may be private or inaccessible.")

        if response.status_code == 403:
            raise ValueError("GitHub API rate limit or permission issue. Add a GitHub token and try again.")

        response.raise_for_status()
        return response.json()

    def get_repo_metadata(self, owner: str, repo: str) -> dict:
        data = self._get(f"{self.base_url}/repos/{owner}/{repo}")

        license_info = data.get("license") or {}

        return {
            "name": data.get("full_name"),
            "description": data.get("description"),
            "default_branch": data.get("default_branch"),
            "stars": data.get("stargazers_count"),
            "forks": data.get("forks_count"),
            "language": data.get("language"),
            "license": license_info.get("spdx_id") if license_info else None,
            "html_url": data.get("html_url"),
        }

    def get_languages(self, owner: str, repo: str) -> dict:
        try:
            return self._get(f"{self.base_url}/repos/{owner}/{repo}/languages")
        except Exception:
            return {}

    def get_readme(self, owner: str, repo: str) -> str | None:
        try:
            data = self._get(f"{self.base_url}/repos/{owner}/{repo}/readme")
            encoded = data.get("content", "")
            if not encoded:
                return None
            return base64.b64decode(encoded).decode("utf-8", errors="replace")
        except Exception:
            return None

    def get_tree(self, owner: str, repo: str, branch: str) -> list[dict]:
        data = self._get(
            f"{self.base_url}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
        )
        return data.get("tree", [])

    def get_file_content(self, owner: str, repo: str, path: str) -> str | None:
        try:
            data = self._get(f"{self.base_url}/repos/{owner}/{repo}/contents/{path}")
            if data.get("encoding") != "base64":
                return None

            raw = base64.b64decode(data.get("content", "")).decode("utf-8", errors="replace")

            max_chars = 12000
            if len(raw) > max_chars:
                return raw[:max_chars] + "\n\n[File truncated for analysis.]"

            return raw
        except Exception:
            return None
