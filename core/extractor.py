import anthropic

from config import MODEL_ID
from core.schemas import JobRequirement, ResumeProfile

client = anthropic.Anthropic()


def extract_job_requirement(jd_text: str) -> JobRequirement:
    response = client.messages.parse(
        model=MODEL_ID,
        max_tokens=2048,
        messages=[{
            "role": "user",
            "content": f"Extract structured requirements from this job description.\n\n{jd_text}",
        }],
        output_format=JobRequirement,
    )
    return response.parsed_output


def extract_resume_profile(resume_text: str) -> ResumeProfile:
    response = client.messages.parse(
        model=MODEL_ID,
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": (
                "Extract a structured profile from this resume. For each project, list only the "
                "skills the project description actually demonstrates, not the candidate's full skill list.\n\n"
                f"{resume_text}"
            ),
        }],
        output_format=ResumeProfile,
    )
    return response.parsed_output
