from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import upload, evaluate, reports, guardrails

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LLM Hallucination Detector",
    description="API for evaluating RAG systems for hallucinations",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(evaluate.router, prefix="/api/evaluate", tags=["Evaluate"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(guardrails.router, prefix="/api/guardrails", tags=["Guardrails"])

@app.on_event("startup")
def startup():
    import app.models
    Base.metadata.create_all(bind=engine)
    print(">>> Tables created successfully")

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Hallucination Detector API is running"}