from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import EvaluationRun, QuestionResult
import io

router = APIRouter()

@router.get("/pdf/{run_id}")
def generate_pdf_report(run_id: int, db: Session = Depends(get_db)):
    """Generate a downloadable PDF report for an evaluation run."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        raise HTTPException(status_code=500, detail="reportlab not installed. Run: pip install reportlab")

    run = db.query(EvaluationRun).filter(EvaluationRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    results = db.query(QuestionResult).filter(QuestionResult.run_id == run_id).all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph(f"Hallucination Evaluation Report", styles['Title']))
    story.append(Paragraph(f"Document: {run.document_name}", styles['Normal']))
    story.append(Spacer(1, 20))

    # Summary table
    summary_data = [
        ['Metric', 'Value'],
        ['Avg Faithfulness', str(run.avg_faithfulness)],
        ['Avg Relevancy', str(run.avg_relevancy)],
        ['Total Questions', str(run.total_questions)],
        ['Hallucinations Found', str(run.hallucination_count)],
        ['Hallucination Rate', f"{round(run.hallucination_count / run.total_questions * 100)}%"],
    ]
    summary_table = Table(summary_data, colWidths=[200, 200])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 24))

    # Results table
    story.append(Paragraph("Per-Question Results", styles['Heading2']))
    story.append(Spacer(1, 12))

    results_data = [['#', 'Question', 'Faithful', 'Relevant', 'Hallucination']]
    for i, r in enumerate(results):
        results_data.append([
            str(i + 1),
            r.question[:80] + ('...' if len(r.question) > 80 else ''),
            str(r.faithfulness_score),
            str(r.relevancy_score),
            'YES 🚨' if r.is_hallucination else 'NO ✅'
        ])

    results_table = Table(results_data, colWidths=[25, 250, 65, 65, 70])
    results_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('WORDWRAP', (0, 0), (-1, -1), True),
    ]))
    story.append(results_table)

    doc.build(story)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{run_id}.pdf"}
    )

@router.get("/health")
def reports_health():
    return {"status": "reports router ok"}