from fastapi import APIRouter, Depends, HTTPException
from schemas.api import GitHubCommentRequest
from github_integration.client import post_comment_to_pr
from database.sqlite import get_db, AnalysisResult
from sqlalchemy.orm import Session

router = APIRouter()

@router.post("/comment")
def post_github_comment(request: GitHubCommentRequest, db: Session = Depends(get_db)):
    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == request.analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis is not yet completed")

    comment_body = f"""## 🚀 AI Change Intelligence Report
    
**Risk Score:** {analysis.risk_score.get('score')} ({analysis.risk_score.get('level')})

### 📦 Affected Services/Modules
{', '.join(analysis.blast_radius.get('modules', [])) or 'None detected'}

### 👥 Affected Teams & Suggested Reviewers
**Teams:** {', '.join(analysis.team_impact.get('affected_teams', []))}
**Reviewers:** {', '.join(analysis.team_impact.get('suggested_reviewers', []))}

### 🧪 Recommended Tests
"""
    for test in analysis.recommended_tests:
        comment_body += f"- **{test.get('category')}**: {', '.join(test.get('tests', []))} (Reason: {test.get('reason')})\n"
        
    comment_body += f"\n### 🤖 AI Summary\n{analysis.ai_summary.get('impact_summary')}\n\n**Explanation:** {analysis.ai_summary.get('explanation')}\n\n**Deployment Recommendation:** {analysis.ai_summary.get('deployment_recommendation')}"
    
    success = post_comment_to_pr(request.repo_url, request.pr_number, comment_body)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to post comment to GitHub. Check if GITHUB_TOKEN is valid.")
        
    return {"message": "Comment posted successfully"}
