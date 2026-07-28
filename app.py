import streamlit as st

from storage.db import init_db

st.set_page_config(page_title="AI Recruitment Screening Bot", layout="wide")
init_db()

st.title("AI Recruitment Screening Bot")
st.write(
    "Use the sidebar to navigate:\n\n"
    "- **Resume Screening** — paste a job description, upload resumes, and get a ranked match "
    "percentage with per-skill evidence.\n"
    "- **Live Interview** — run a short voice-based screening interview with a candidate you've "
    "already screened."
)
st.info(
    "Set ANTHROPIC_API_KEY in a .env file (see .env.example) before using either page."
)
