import anthropic

from config import MODEL_ID
from core.schemas import (
    AnswerEvaluation,
    InterviewQuestion,
    JobRequirement,
    MatchResult,
    ResumeProfile,
)

client = anthropic.Anthropic()

MAX_QUESTIONS = 5


def next_question(
    job: JobRequirement,
    resume: ResumeProfile,
    match: MatchResult,
    history: list[dict],
) -> InterviewQuestion:
    history_text = "\n".join(f"Q: {h['question']}\nA: {h['answer']}" for h in history) or "(no questions asked yet)"
    force_final = len(history) >= MAX_QUESTIONS - 1

    prompt = f"""You are conducting a brief initial screening interview for this role. Ask one \
question at a time, focused on verifying the candidate's claimed skills and probing the gaps \
identified during resume screening. Keep questions conversational and specific — reference an \
actual project or skill from their resume where possible.

Job: {job.model_dump_json()}
Candidate resume profile: {resume.model_dump_json()}
Resume screening gaps: {match.gaps}

Conversation so far:
{history_text}

{"This must be the final question of the interview — set is_final to true." if force_final else "Set is_final to true only if you have covered the most important gaps and asking more would not add value; otherwise false."}

Ask the next question now."""

    response = client.messages.parse(
        model=MODEL_ID,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
        output_format=InterviewQuestion,
    )
    return response.parsed_output


def evaluate_answer(question: str, answer: str) -> AnswerEvaluation:
    prompt = f"""Evaluate this candidate's spoken interview answer on a 0-10 scale for relevance, \
specificity, and evidence of real experience. The answer was transcribed from speech, so ignore \
minor grammar or transcription artifacts.

Question: {question}
Answer: {answer}
"""
    response = client.messages.parse(
        model=MODEL_ID,
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
        output_format=AnswerEvaluation,
    )
    return response.parsed_output
