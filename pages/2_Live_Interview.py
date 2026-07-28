import json

import streamlit as st

from components.speech_component import speech_turn
from core.interview_engine import evaluate_answer, next_question
from core.schemas import JobRequirement, MatchResult, ResumeProfile
from storage.db import get_connection, init_db, save_interview_session

init_db()
st.title("Live Interview")
st.caption(
    "Uses your browser's built-in text-to-speech and speech recognition — no extra API key "
    "needed. Use Chrome or Edge and allow microphone access when prompted."
)

conn = get_connection()
rows = conn.execute(
    """
    SELECT c.id, c.name, c.job_id, c.profile_json, m.result_json, j.requirement_json
    FROM candidates c
    JOIN match_results m ON m.candidate_id = c.id
    JOIN job_descriptions j ON j.id = c.job_id
    ORDER BY c.created_at DESC
    """
).fetchall()
conn.close()

if not rows:
    st.info("Screen at least one candidate on the Resume Screening page first.")
    st.stop()

options = {f"{r['name']} (match {json.loads(r['result_json'])['overall_score']}%)": r for r in rows}
choice = st.selectbox("Select a candidate to interview", list(options.keys()))
selected = options[choice]

if st.session_state.get("interview_candidate_id") != selected["id"]:
    st.session_state.interview_candidate_id = selected["id"]
    st.session_state.interview_history = []
    st.session_state.interview_done = False
    st.session_state.pending_question = None

profile = ResumeProfile.model_validate_json(selected["profile_json"])
job = JobRequirement.model_validate_json(selected["requirement_json"])
match = MatchResult.model_validate_json(selected["result_json"])

if not st.session_state.interview_done:
    if st.session_state.pending_question is None:
        with st.spinner("Preparing question..."):
            st.session_state.pending_question = next_question(
                job, profile, match, st.session_state.interview_history
            )

    q = st.session_state.pending_question
    answer = speech_turn(q.question, key=f"turn-{len(st.session_state.interview_history)}")

    if answer:
        with st.spinner("Evaluating answer..."):
            evaluation = evaluate_answer(q.question, answer)
        st.session_state.interview_history.append(
            {
                "question": q.question,
                "answer": answer,
                "score": evaluation.score,
                "feedback": evaluation.feedback,
            }
        )
        if q.is_final:
            st.session_state.interview_done = True
        else:
            st.session_state.pending_question = None
        st.rerun()

    if st.session_state.interview_history:
        st.subheader("Transcript so far")
        for turn in st.session_state.interview_history:
            st.write(f"**Q:** {turn['question']}")
            st.write(f"**A:** {turn['answer']}")
            st.caption(f"Score: {turn['score']}/10 — {turn['feedback']}")

if st.session_state.interview_done:
    st.success("Interview complete.")
    history = st.session_state.interview_history
    overall = round(sum(t["score"] for t in history) / max(len(history), 1), 1)
    st.metric("Interview score", f"{overall}/10")
    if st.button("Save interview to candidate record"):
        summary = "; ".join(f"{t['question']} -> {t['feedback']}" for t in history)
        save_interview_session(selected["id"], history, overall, summary)
        st.success("Saved.")
