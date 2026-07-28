import anthropic

from config import MODEL_ID
from core.schemas import JobRequirement, MatchResult, ResumeProfile

client = anthropic.Anthropic()


def match_candidate(resume: ResumeProfile, job: JobRequirement) -> MatchResult:
    prompt = f"""Compare this candidate against the job requirements. For each must-have and \
nice-to-have skill, determine whether the candidate's resume demonstrates it — cite the specific \
project or experience entry as evidence, not just a keyword match. A skill only mentioned in a \
generic skills list with no supporting project counts as weaker evidence than a skill described \
in a project. Weight must-have skills more heavily than nice-to-have skills in the overall score.

Job requirements:
{job.model_dump_json(indent=2)}

Candidate profile:
{resume.model_dump_json(indent=2)}
"""
    response = client.messages.parse(
        model=MODEL_ID,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
        output_format=MatchResult,
    )
    return response.parsed_output
