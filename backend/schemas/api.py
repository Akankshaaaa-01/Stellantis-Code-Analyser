from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class PRAnalysisRequest(BaseModel):
    repo_url: str
    pr_number: int

class RepositoryAnalysisRequest(BaseModel):
    repo_url: str
    
class GitHubCommentRequest(BaseModel):
    analysis_id: str
    repo_url: str
    pr_number: int

class AnalysisResponse(BaseModel):
    id: str
    status: str
    message: str

class RiskScore(BaseModel):
    score: int
    level: str
    reasons: List[str]

class TestRecommendation(BaseModel):
    category: str
    tests: List[str]
    reason: str

class TeamImpact(BaseModel):
    affected_teams: List[str]
    suggested_reviewers: List[str]

class AISummary(BaseModel):
    impact_summary: str
    deployment_recommendation: str
    explanation: str
    reviewer_summary: str
