from sqlalchemy.orm import Session
from .models import GuardrailAlert

THRESHOLDS = {
    "faithfulness": 0.7,
    "relevancy": 0.6,
    "hallucination_rate": 0.3
}

def run_guardrails(run_id: int, document_name: str, summary: dict, db: Session) -> list:
    """Check evaluation results against thresholds and fire alerts."""
    alerts = []

    # Check faithfulness
    if summary["avg_faithfulness"] < THRESHOLDS["faithfulness"]:
        severity = "critical" if summary["avg_faithfulness"] < 0.5 else "warning"
        alert = GuardrailAlert(
            run_id=run_id,
            document_name=document_name,
            alert_type="LOW_FAITHFULNESS",
            message=f"Avg faithfulness {summary['avg_faithfulness']} is below threshold {THRESHOLDS['faithfulness']}. RAG system is making up information.",
            severity=severity,
            metric_value=summary["avg_faithfulness"],
            threshold=THRESHOLDS["faithfulness"]
        )
        db.add(alert)
        alerts.append(alert)

    # Check relevancy
    if summary["avg_relevancy"] < THRESHOLDS["relevancy"]:
        severity = "critical" if summary["avg_relevancy"] < 0.4 else "warning"
        alert = GuardrailAlert(
            run_id=run_id,
            document_name=document_name,
            alert_type="LOW_RELEVANCY",
            message=f"Avg relevancy {summary['avg_relevancy']} is below threshold {THRESHOLDS['relevancy']}. RAG system is going off-topic.",
            severity=severity,
            metric_value=summary["avg_relevancy"],
            threshold=THRESHOLDS["relevancy"]
        )
        db.add(alert)
        alerts.append(alert)

    # Check hallucination rate
    if summary["hallucination_rate"] > THRESHOLDS["hallucination_rate"]:
        severity = "critical" if summary["hallucination_rate"] > 0.5 else "warning"
        alert = GuardrailAlert(
            run_id=run_id,
            document_name=document_name,
            alert_type="HIGH_HALLUCINATION_RATE",
            message=f"Hallucination rate {summary['hallucination_rate']*100:.0f}% exceeds threshold {THRESHOLDS['hallucination_rate']*100:.0f}%. System NOT safe for production.",
            severity=severity,
            metric_value=summary["hallucination_rate"],
            threshold=THRESHOLDS["hallucination_rate"]
        )
        db.add(alert)
        alerts.append(alert)

    db.commit()

    print(f">>> Guardrails fired {len(alerts)} alerts for run {run_id}")
    return alerts