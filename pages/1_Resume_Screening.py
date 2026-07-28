import json

import streamlit as st

from core.extractor import extract_job_requirement, extract_resume_profile
from core.matcher import match_candidate
from core.parser import extract_text_from_upload
from storage.db import (
    get_candidates_for_job,
    init_db,
    save_candidate,
    save_job_description,
    save_match_result,
)

init_db()
st.title("Resume Screening")

st.header("1. Job description")
jd_text_input = st.text_area("Paste the job description", height=200)
jd_file = st.file_uploader("Or upload a JD file", type=["pdf", "docx", "txt", "md"])

if "job_id" not in st.session_state:
    st.session_state.job_id = None
    st.session_state.job_requirement = None

if st.button("Parse job description"):
    jd_text = extract_text_from_upload(jd_file) if jd_file else jd_text_input
    if not jd_text.strip():
        st.error("Provide a job description first.")
    else:
        with st.spinner("Extracting requirements..."):
            requirement = extract_job_requirement(jd_text)
            job_id = save_job_description(requirement.title, jd_text, requirement)
        st.session_state.job_id = job_id
        st.session_state.job_requirement = requirement
        st.success(f"Parsed requirements for: {requirement.title}")

if st.session_state.job_requirement:
    req = st.session_state.job_requirement
    with st.expander("Parsed requirements", expanded=False):
        st.write("**Must-have skills:**", ", ".join(req.must_have_skills) or "none listed")
        st.write("**Nice-to-have skills:**", ", ".join(req.nice_to_have_skills) or "none listed")
        st.write("**Responsibilities:**")
        for r in req.responsibilities:
            st.write(f"- {r}")

    st.header("2. Candidate resumes")
    resume_files = st.file_uploader(
        "Upload one or more resumes", type=["pdf", "docx", "txt", "md"], accept_multiple_files=True
    )

    if st.button("Screen candidates") and resume_files:
        progress = st.progress(0.0)
        for i, f in enumerate(resume_files):
            with st.spinner(f"Screening {f.name}..."):
                resume_text = extract_text_from_upload(f)
                profile = extract_resume_profile(resume_text)
                result = match_candidate(profile, req)
                candidate_id = save_candidate(st.session_state.job_id, profile.candidate_name, resume_text, profile)
                save_match_result(candidate_id, result)
            progress.progress((i + 1) / len(resume_files))
        st.success("Screening complete.")

    st.header("3. Ranked candidates")
    rows = get_candidates_for_job(st.session_state.job_id)
    if not rows:
        st.info("No candidates screened yet for this job.")
    else:
        for row in rows:
            result = json.loads(row["result_json"])
            with st.expander(f"{row['name']} — {row['overall_score']}% match"):
                st.write(result["summary"])
                st.write("**Skill breakdown:**")
                for sm in result["skill_matches"]:
                    mark = "matched" if sm["matched"] else "gap"
                    evidence = f" — {sm['evidence']}" if sm.get("evidence") else ""
                    st.write(f"- ({mark}) {sm['skill']}{evidence}")
                if result["gaps"]:
                    st.write("**Gaps:**", ", ".join(result["gaps"]))
