from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import analyze, github
from database.sqlite import engine, Base, migrate_schema
from dotenv import load_dotenv
import os

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

Base.metadata.create_all(bind=engine)
migrate_schema()

app = FastAPI(title="IGNITE Change Impact Analysis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze.router, prefix="/analyze", tags=["Analyze"])
app.include_router(github.router, prefix="/github", tags=["GitHub"])

@app.get("/")
def root():
    return {"message": "Welcome to IGNITE Change Impact Analysis API", "status": "ok"}

@app.get("/health")
def health():
    return {"status": "healthy"}
