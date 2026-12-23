from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas.api import PRAnalysisRequest, RepositoryAnalysisRequest, AnalysisResponse
from database.sqlite import get_db, SessionLocal, AnalysisResult
import uuid
import os
from services import git_service, graph_service, risk_service, ai_service
from analyzers import blast_radius, team_impact

router = APIRouter()

SAMPLE_REPO_PATH = os.path.join(os.path.dirname(__file__), "..", "demo", "sample_repo")

def _run_analysis_pipeline(repo_path: str, changed_files: list[str]) -> dict:
    graph = graph_service.build_graph(repo_path)
    affected_data = blast_radius.calculate(graph, changed_files)
    risk_score = risk_service.calculate_risk(graph, changed_files, affected_data)
    team_data = team_impact.analyze(repo_path, affected_data)
    ai_summary = ai_service.generate_summary(
        changed_files, affected_data, risk_score, git_service.read_diff(repo_path))
    recommended_tests = ai_service.recommend_tests(affected_data)
    impact_graph = graph_service.extract_subgraph(
        graph, affected_data["files"], changed_files
    )
    graph_data = graph_service.graph_to_dict(impact_graph)
    return {
        "changed_files": changed_files,
        "graph_data": graph_data,
        "blast_radius": affected_data,
        "risk_score": risk_score,
        "team_impact": team_data,
        "ai_summary": ai_summary,
        "recommended_tests": recommended_tests,
    }

def process_analysis(analysis_id: str, repo_url: str, pr_number: int):
    db = SessionLocal()
    try:
        print(f"Starting analysis {analysis_id} for {repo_url} PR {pr_number}")
        repo_path, changed_files = git_service.clone_and_get_changes(repo_url, pr_number, analysis_id)
        result = _run_analysis_pipeline(repo_path, changed_files)
        analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
        if analysis:
            analysis.status = "completed"
            for key, value in result.items():
                setattr(analysis, key, value)
            db.commit()
    except Exception as e:
        print(f"Analysis failed: {str(e)}")
        analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
        if analysis:
            analysis.status = "failed"
            db.commit()
    finally:
        git_service.cleanup_work_dir(analysis_id)
        db.close()

def process_repository_analysis(analysis_id: str, repo_url: str):
    db = SessionLocal()
    try:
        print(f"Starting repository analysis {analysis_id} for {repo_url}")
        repo_path, changed_files = git_service.clone_and_get_latest_changes(repo_url, analysis_id)
        result = _run_analysis_pipeline(repo_path, changed_files)
        analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
        if analysis:
            analysis.status = "completed"
            for key, value in result.items():
                setattr(analysis, key, value)
            db.commit()
    except Exception as e:
        print(f"Repository analysis failed: {str(e)}")
        analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
        if analysis:
            analysis.status = "failed"
            db.commit()
    finally:
        git_service.cleanup_work_dir(analysis_id)
        db.close()

def process_demo_analysis(analysis_id: str):
    db = SessionLocal()
    try:
        print(f"Starting instant demo analysis {analysis_id}")
        repo_path, changed_files = git_service.clone_local_sample(
            analysis_id, os.path.abspath(SAMPLE_REPO_PATH)
        )
        result = _run_analysis_pipeline(repo_path, changed_files)
        analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
        if analysis:
            analysis.status = "completed"
            for key, value in result.items():
                setattr(analysis, key, value)
            db.commit()
    except Exception as e:
        print(f"Demo analysis failed: {str(e)}")
        analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
        if analysis:
            analysis.status = "failed"
            db.commit()
    finally:
        git_service.cleanup_work_dir(analysis_id)
        db.close()

def _serialize_analysis(analysis: AnalysisResult) -> dict:
    return {
        "id": analysis.id,
        "status": analysis.status,
        "repo_url": analysis.repo_url,
        "pr_number": analysis.pr_number,
        "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        "changed_files": analysis.changed_files or [],
        "graph_data": analysis.graph_data,
        "blast_radius": analysis.blast_radius,
        "risk_score": analysis.risk_score,
        "team_impact": analysis.team_impact,
        "ai_summary": analysis.ai_summary,
        "recommended_tests": analysis.recommended_tests,
    }

@router.get("")
def list_analyses(db: Session = Depends(get_db)):
    analyses = (
        db.query(AnalysisResult)
        .order_by(AnalysisResult.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": a.id,
            "status": a.status,
            "repo_url": a.repo_url,
            "pr_number": a.pr_number,
            "created_at": a.created_at.isoformat() if a.created_at else None,
            "risk_score": a.risk_score,
        }
        for a in analyses
    ]

@router.post("/pr", response_model=AnalysisResponse)
def analyze_pr(request: PRAnalysisRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    analysis_id = str(uuid.uuid4())

    db_analysis = AnalysisResult(
        id=analysis_id,
        repo_url=request.repo_url,
        pr_number=request.pr_number,
        status="pending",
    )
    db.add(db_analysis)
    db.commit()

    background_tasks.add_task(process_analysis, analysis_id, request.repo_url, request.pr_number)

    return AnalysisResponse(id=analysis_id, status="pending", message="Analysis started in the background.")

@router.post("/repository", response_model=AnalysisResponse)
def analyze_repository(request: RepositoryAnalysisRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    analysis_id = str(uuid.uuid4())

    db_analysis = AnalysisResult(
        id=analysis_id,
        repo_url=request.repo_url,
        pr_number=None,
        status="pending",
    )
    db.add(db_analysis)
    db.commit()

    background_tasks.add_task(process_repository_analysis, analysis_id, request.repo_url)

    return AnalysisResponse(id=analysis_id, status="pending", message="Repository analysis started in the background.")

@router.post("/demo", response_model=AnalysisResponse)
def analyze_demo(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Instant offline demo — no GitHub token or network required."""
    analysis_id = str(uuid.uuid4())

    db_analysis = AnalysisResult(
        id=analysis_id,
        repo_url="demo://ignite/sample-checkout-api",
        pr_number=0,
        status="pending",
    )
    db.add(db_analysis)
    db.commit()

    background_tasks.add_task(process_demo_analysis, analysis_id)

    return AnalysisResponse(id=analysis_id, status="pending", message="Demo analysis started (instant, offline).")

@router.get("/{analysis_id}")
def get_analysis(analysis_id: str, db: Session = Depends(get_db)):
    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    return _serialize_analysis(analysis)
