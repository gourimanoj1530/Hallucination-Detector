from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import EvaluationRun, QuestionResult
from ..scoring_service import run_full_evaluation
from ..rag_service import get_vectorstore
from ..guardrails_service import run_guardrails

router = APIRouter()

class EvaluateRequest(BaseModel):
    collection_name: str
    document_name: str

@router.post("/")
def evaluate_document(request: EvaluateRequest, db: Session = Depends(get_db)):
    try:
        vectorstore = get_vectorstore(request.collection_name)
        docs = vectorstore.similarity_search("summary overview introduction", k=4)
        context_text = " ".join([doc.page_content for doc in docs])

        eval_result = run_full_evaluation(context_text, request.collection_name)
        summary = eval_result["summary"]

        run = EvaluationRun(
            document_name=request.document_name,
            avg_faithfulness=summary["avg_faithfulness"],
            avg_relevancy=summary["avg_relevancy"],
            total_questions=summary["total_questions"],
            hallucination_count=summary["hallucination_count"]
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        for r in eval_result["results"]:
            qr = QuestionResult(
                run_id=run.id,
                question=r["question"],
                answer=r["answer"],
                context=r["context"],
                faithfulness_score=r["faithfulness_score"],
                relevancy_score=r["relevancy_score"],
                is_hallucination=r["is_hallucination"]
            )
            db.add(qr)
        db.commit()

        fired_alerts = run_guardrails(run.id, request.document_name, summary, db)
        alerts = [
            {
                "alert_type": a.alert_type,
                "message": a.message,
                "severity": a.severity,
                "metric_value": a.metric_value,
                "threshold": a.threshold
            }
            for a in fired_alerts
        ]

        return {
            "run_id": run.id,
            "document_name": request.document_name,
            "summary": summary,
            "results": eval_result["results"],
            "alerts": alerts,
            "questions": [r["question"] for r in eval_result["results"]]
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/runs")
def get_all_runs(db: Session = Depends(get_db)):
    runs = db.query(EvaluationRun).order_by(EvaluationRun.created_at.desc()).all()
    return runs

@router.get("/runs/{run_id}")
def get_run_results(run_id: int, db: Session = Depends(get_db)):
    results = db.query(QuestionResult).filter(QuestionResult.run_id == run_id).all()
    return results

@router.get("/health")
def evaluate_health():
    return {"status": "evaluate router ok"}

@router.post("/questions")
def generate_questions_only(request: EvaluateRequest):
    """Generate questions from document without running full evaluation."""
    from ..rag_service import get_vectorstore
    from ..scoring_service import generate_questions
    
    vectorstore = get_vectorstore(request.collection_name)
    docs = vectorstore.similarity_search("summary overview introduction", k=4)
    context_text = " ".join([doc.page_content for doc in docs])
    questions = generate_questions(context_text)
    return {"questions": questions}