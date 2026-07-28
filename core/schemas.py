from pydantic import BaseModel, Field


class ProjectEvidence(BaseModel):
    name: str
    description: str
    skills_used: list[str]


class ResumeProfile(BaseModel):
    candidate_name: str
    email: str | None = None
    total_experience_years: float | None = None
    skills: list[str]
    projects: list[ProjectEvidence]


class JobRequirement(BaseModel):
    title: str
    must_have_skills: list[str]
    nice_to_have_skills: list[str]
    responsibilities: list[str]


class SkillMatch(BaseModel):
    skill: str
    matched: bool
    evidence: str | None = None
    project_name: str | None = None


class MatchResult(BaseModel):
    overall_score: int = Field(ge=0, le=100)
    skill_matches: list[SkillMatch]
    gaps: list[str]
    summary: str


class InterviewQuestion(BaseModel):
    question: str
    targets_skill: str | None = None
    is_final: bool = False


class AnswerEvaluation(BaseModel):
    score: int = Field(ge=0, le=10)
    feedback: str
