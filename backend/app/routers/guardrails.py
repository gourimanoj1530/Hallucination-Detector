from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import GuardrailAlert

router = APIRouter()

@router.get("/alerts")
def get_all_alerts(db: Session = Depends(get_db)):
    """Get all guardrail alerts across all runs."""
    alerts = db.query(GuardrailAlert).order_by(GuardrailAlert.created_at.desc()).all()
    return alerts

@router.get("/alerts/{run_id}")
def get_alerts_for_run(run_id: int, db: Session = Depends(get_db)):
    """Get guardrail alerts for a specific evaluation run."""
    alerts = db.query(GuardrailAlert).filter(GuardrailAlert.run_id == run_id).all()
    return alerts

@router.get("/thresholds")
def get_thresholds():
    """Get current guardrail thresholds."""
    return {
        "faithfulness_min": 0.7,
        "relevancy_min": 0.6,
        "hallucination_rate_max": 0.3,
        "description": "If metrics breach these thresholds, the RAG system is NOT safe for production."
    }

@router.get("/health")
def guardrails_health():
    return {"status": "guardrails router ok"}