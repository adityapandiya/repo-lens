import streamlit as st


def get_cache():
    return st.session_state.setdefault("repo_explainer_cache", {})
