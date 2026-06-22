import streamlit as st

from src.application.analyzer import analyze_repository
from src.domain.url_parser import parse_github_url
from src.infrastructure.github_client import GitHubClient
from src.infrastructure.llm_client import LLMClient
from src.infrastructure.cache import get_cache


st.set_page_config(page_title="GitHub Repo Explainer", page_icon="📘", layout="wide")

st.title("📘 GitHub Repo Explainer")
st.write("Paste a public GitHub repository URL and get a grounded explanation of what it does, how it works, and where to start reading.")

repo_url = st.text_input(
    "GitHub Repository URL",
    placeholder="https://github.com/owner/repo"
)

analyze_clicked = st.button("Analyze Repository", type="primary")

if analyze_clicked:
    try:
        owner, repo = parse_github_url(repo_url)

        github_token = st.secrets.get("GITHUB_TOKEN", None)
        llm_api_key = st.secrets.get("OPENAI_API_KEY", None)

        if not llm_api_key:
            st.error("Missing OPENAI_API_KEY. Add it to Streamlit secrets or .env for local development.")
            st.stop()

        github = GitHubClient(token=github_token)
        llm = LLMClient(api_key=llm_api_key)
        cache = get_cache()

        with st.spinner("Analyzing repository. This may take 30 to 60 seconds..."):
            result = analyze_repository(
                owner=owner,
                repo=repo,
                github=github,
                llm=llm,
                cache=cache
            )

        st.success("Analysis complete")

        metadata = result["metadata"]

        st.subheader("Repository Metadata")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Stars", metadata.get("stars", 0))
        c2.metric("Forks", metadata.get("forks", 0))
        c3.metric("Default Branch", metadata.get("default_branch", "unknown"))
        c4.metric("Primary Language", metadata.get("language", "unknown"))

        st.write(f"**Description:** {metadata.get('description') or 'No description provided.'}")
        st.write(f"**License:** {metadata.get('license') or 'No license detected.'}")

        st.subheader("AI Explanation")
        st.markdown(result["final_explanation"])

        st.subheader("Selected Files Used")
        for file_info in result["selected_files"]:
            with st.expander(f"{file_info['path']}"):
                st.write(f"**Reason selected:** {file_info['reason']}")
                st.write(f"**Score:** {file_info['score']}")

        st.subheader("Repository Tree Preview")
        st.code(result["tree_preview"], language="text")

    except ValueError as e:
        st.error(str(e))
    except Exception as e:
        st.error(f"Something went wrong: {e}")
