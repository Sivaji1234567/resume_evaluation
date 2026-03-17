from pydantic import BaseModel
from typing import Optional


class GitHubData(BaseModel):
    username: str
    profile_url: str
    public_repos: int
    followers: int
    total_stars: int
    total_forks: int
    top_languages: list[str]
    recent_activity: bool


class CandidateResult(BaseModel):
    filename: str
    name: Optional[str] = None
    email: Optional[str] = None
    github_url: Optional[str] = None
    matched_skills: dict[str, list[str]] = {}
    skill_score: float = 0.0
    github_data: Optional[GitHubData] = None
    github_score: float = 0.0
    total_score: float = 0.0


class SessionResult(BaseModel):
    session_id: str
    total_resumes: int
    candidates: list[CandidateResult]
