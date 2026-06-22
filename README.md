# GitHub Repo Explainer

GitHub Repo Explainer is a Streamlit AI web app that accepts a public GitHub repository URL and generates a grounded explanation of the repository.

## Features

- Validates public GitHub repository URLs
- Fetches repository metadata
- Retrieves README content
- Inspects repository tree
- Selects 5 to 10 important files
- Uses staged AI analysis
- Produces structured explanations
- Shows selected files and reasons

## Output Sections

The app explains:

- What the repository does
- Main technologies used
- Likely architecture
- Files to read first
- How to run locally
- Potential improvements

## Setup

```bash
git clone <your-repo-url>
cd github-repo-explainer
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Environment Secrets

For local development, create a `.streamlit/secrets.toml` file:

```toml
OPENAI_API_KEY = "your-openai-api-key"
GITHUB_TOKEN = "your-github-token"
```

`GITHUB_TOKEN` is optional but recommended to avoid GitHub rate limits.

## Run

```bash
streamlit run app.py
```

## Deploy

You can deploy this app on Streamlit Community Cloud.

1. Push this project to GitHub.
2. Create a Streamlit Community Cloud app.
3. Add `OPENAI_API_KEY` and `GITHUB_TOKEN` in app secrets.
4. Deploy.
