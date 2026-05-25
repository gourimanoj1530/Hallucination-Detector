export interface QuestionResult {
  id: number;
  run_id: number;
  question: string;
  answer: string;
  context: string;
  faithfulness_score: number;
  relevancy_score: number;
  is_hallucination: boolean;
}

export interface EvaluationSummary {
  total_questions: number;
  avg_faithfulness: number;
  avg_relevancy: number;
  hallucination_count: number;
  hallucination_rate: number;
}

export interface EvaluationRun {
  id: number;
  document_name: string;
  created_at: string;
  avg_faithfulness: number;
  avg_relevancy: number;
  total_questions: number;
  hallucination_count: number;
}

export interface EvaluationResult {
  run_id: number;
  document_name: string;
  summary: EvaluationSummary;
  results: QuestionResult[];
}

export interface QuestionResult {
  id: number;
  run_id: number;
  question: string;
  answer: string;
  context: string;
  faithfulness_score: number;
  relevancy_score: number;
  is_hallucination: boolean;
}

export interface EvaluationSummary {
  total_questions: number;
  avg_faithfulness: number;
  avg_relevancy: number;
  hallucination_count: number;
  hallucination_rate: number;
}

export interface EvaluationRun {
  id: number;
  document_name: string;
  created_at: string;
  avg_faithfulness: number;
  avg_relevancy: number;
  total_questions: number;
  hallucination_count: number;
}

export interface EvaluationResult {
  run_id: number;
  document_name: string;
  summary: EvaluationSummary;
  results: QuestionResult[];
}

export interface GuardrailAlert {
  alert_type: string;
  message: string;
  severity: string;
  metric_value: number;
  threshold: number;
}
