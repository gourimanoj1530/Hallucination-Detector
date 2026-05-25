from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.sql import func
from .database import Base

class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id = Column(Integer, primary_key=True, index=True)
    document_name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    avg_faithfulness = Column(Float)
    avg_relevancy = Column(Float)
    total_questions = Column(Integer)
    hallucination_count = Column(Integer)

class QuestionResult(Base):
    __tablename__ = "question_results"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, nullable=False)
    question = Column(Text)
    answer = Column(Text)
    context = Column(Text)
    faithfulness_score = Column(Float)
    relevancy_score = Column(Float)
    is_hallucination = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class GuardrailAlert(Base):
    __tablename__ = "guardrail_alerts"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, nullable=False)
    document_name = Column(String, nullable=False)
    alert_type = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String, nullable=False)  # "warning" or "critical"
    metric_value = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())