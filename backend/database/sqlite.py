from sqlalchemy import create_engine, Column, Integer, String, JSON, DateTime, text
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./ignite.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class AnalysisResult(Base):
    __tablename__ = "analyses"
    
    id = Column(String, primary_key=True, index=True)
    repo_url = Column(String, index=True)
    pr_number = Column(Integer, nullable=True)
    status = Column(String)  # pending, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    
    changed_files = Column(JSON, nullable=True)
    graph_data = Column(JSON, nullable=True)
    blast_radius = Column(JSON, nullable=True)
    risk_score = Column(JSON, nullable=True)
    team_impact = Column(JSON, nullable=True)
    ai_summary = Column(JSON, nullable=True)
    recommended_tests = Column(JSON, nullable=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def migrate_schema():
    """Add changed_files column if missing (safe for existing SQLite DBs)."""
    with engine.connect() as conn:
        result = conn.execute(text("PRAGMA table_info(analyses)"))
        columns = {row[1] for row in result}
        if "changed_files" not in columns:
            conn.execute(text("ALTER TABLE analyses ADD COLUMN changed_files JSON"))
            conn.commit()
