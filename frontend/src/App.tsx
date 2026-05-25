import React, { useState, useRef } from 'react';
import { EvaluationResult, QuestionResult, GuardrailAlert } from './types';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { uploadDocument, evaluateDocument, generateQuestions } from './api';

function Spinner({ questions }: { questions: string[] }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '32px 0', gap: 16 }}>
      <div style={{ width: 48, height: 48, border: '5px solid #e5e7eb', borderTop: '5px solid #2563eb', borderRadius: '50%', animation: 'spin 0.9s linear infinite' }} />
      <p style={{ color: '#6b7280', fontSize: 14, margin: 0, fontWeight: 600 }}>
        {questions.length === 0 ? 'Generating questions...' : `Scoring ${questions.length} questions...`}
      </p>
      <p style={{ color: '#9ca3af', fontSize: 12, margin: 0 }}>
        {questions.length === 0
          ? 'Llama is reading your document and creating test questions'
          : 'Querying RAG, scoring faithfulness, relevancy, running guardrails'}
      </p>
      <style>{'@keyframes spin { to { transform: rotate(360deg); } }'}</style>
      {questions.length > 0 && (
        <div style={{ width: '100%', maxWidth: 600, background: '#f8fafc', border: '1px solid #e5e7eb', borderRadius: 10, padding: 16, marginTop: 8 }}>
          <div style={{ fontSize: 12, fontWeight: 600, color: '#374151', marginBottom: 10 }}>
            Questions to evaluate ({questions.length}):
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {questions.map((q, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 8 }}>
                <span style={{ background: '#2563eb', color: 'white', borderRadius: '50%', width: 20, height: 20, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 10, fontWeight: 700, flexShrink: 0, marginTop: 2 }}>{i + 1}</span>
                <span style={{ fontSize: 13, color: '#374151', lineHeight: 1.5 }}>{q}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function AlertBanner({ alerts }: { alerts: GuardrailAlert[] }) {
  if (!alerts || alerts.length === 0) {
    return (
      <div style={{ background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: 10, padding: '16px 20px', marginBottom: 24, display: 'flex', alignItems: 'center', gap: 12 }}>
        <span style={{ fontSize: 20 }}>✅</span>
        <div>
          <div style={{ fontWeight: 600, color: '#15803d', fontSize: 14 }}>All guardrails passed</div>
          <div style={{ color: '#16a34a', fontSize: 13 }}>Faithfulness, relevancy and hallucination rate are within safe thresholds. System is production-ready.</div>
        </div>
      </div>
    );
  }
  return (
    <div style={{ marginBottom: 24 }}>
      {alerts.map((alert, i) => (
        <div key={i} style={{ background: alert.severity === 'critical' ? '#fef2f2' : '#fffbeb', border: `1px solid ${alert.severity === 'critical' ? '#fca5a5' : '#fcd34d'}`, borderLeft: `4px solid ${alert.severity === 'critical' ? '#dc2626' : '#d97706'}`, borderRadius: 10, padding: '16px 20px', marginBottom: 12, display: 'flex', alignItems: 'flex-start', gap: 12 }}>
          <span style={{ fontSize: 20, flexShrink: 0 }}>{alert.severity === 'critical' ? '🚨' : '⚠️'}</span>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
              <span style={{ fontWeight: 700, color: alert.severity === 'critical' ? '#b91c1c' : '#92400e', fontSize: 14 }}>{alert.severity.toUpperCase()} — {alert.alert_type.replace(/_/g, ' ')}</span>
              <span style={{ background: alert.severity === 'critical' ? '#dc2626' : '#d97706', color: 'white', borderRadius: 4, padding: '2px 8px', fontSize: 11, fontWeight: 600 }}>{alert.severity}</span>
            </div>
            <div style={{ color: alert.severity === 'critical' ? '#b91c1c' : '#92400e', fontSize: 13 }}>{alert.message}</div>
            <div style={{ marginTop: 6, fontSize: 12, color: '#6b7280' }}>Measured: <strong>{alert.metric_value.toFixed(2)}</strong> | Threshold: <strong>{alert.threshold}</strong></div>
          </div>
        </div>
      ))}
      <div style={{ background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: 8, padding: '10px 16px', fontSize: 12, color: '#1d4ed8' }}>
        Guardrail thresholds: Faithfulness min 0.7 | Relevancy min 0.6 | Hallucination rate max 30%
      </div>
    </div>
  );
}

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [pastedText, setPastedText] = useState('');
  const [inputMode, setInputMode] = useState<'file' | 'text'>('file');
  const [uploading, setUploading] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [evalResult, setEvalResult] = useState<EvaluationResult | null>(null);
  const [alerts, setAlerts] = useState<GuardrailAlert[]>([]);
  const [error, setError] = useState<string>('');
  const [liveQuestions, setLiveQuestions] = useState<string[]>([]);

  const handleUpload = async () => {
    setUploading(true); setError('');
    try {
      let result;
      if (inputMode === 'file' && file) {
        result = await uploadDocument(file);
      } else if (inputMode === 'text' && pastedText.trim()) {
        const blob = new Blob([pastedText], { type: 'text/plain' });
        const textFile = new File([blob], 'pasted_content.txt', { type: 'text/plain' });
        result = await uploadDocument(textFile);
      } else {
        setError('Please provide a file or paste some text.');
        setUploading(false);
        return;
      }
      setUploadResult(result);
    } catch (e: any) { setError(e.response?.data?.detail || 'Upload failed'); }
    setUploading(false);
  };

  const handleEvaluate = async () => {
  if (!uploadResult) return;
  setEvaluating(true); setError(''); setAlerts([]); setLiveQuestions([]);
  
  try {
    // Step 1 — generate and show questions immediately
    const { questions } = await generateQuestions(
      uploadResult.collection_name,
      uploadResult.filename
    );
    setLiveQuestions(questions);

    // Step 2 — run full evaluation (scoring happens here)
    const result = await evaluateDocument(
      uploadResult.collection_name,
      uploadResult.filename
    );
    setEvalResult(result);
    setAlerts(result.alerts || []);
  } catch (e: any) {
    setError(e.response?.data?.detail || 'Evaluation failed');
  }
  setEvaluating(false);
};

  const chartData = evalResult?.results.map((r: QuestionResult, i: number) => ({
    name: `Q${i + 1}`, faithfulness: r.faithfulness_score, relevancy: r.relevancy_score, hallucination: r.is_hallucination
  })) || [];

  const er = evalResult;

  return (
    <div style={{ fontFamily: 'system-ui', maxWidth: 1100, margin: '0 auto', padding: 32 }}>
      <div style={{ marginBottom: 32, borderBottom: '1px solid #f0f0f0', paddingBottom: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
          <h1 style={{ fontSize: 26, fontWeight: 700, margin: 0, color: '#111' }}>LLM Hallucination Detector</h1>
          <span style={{ background: '#eff6ff', color: '#2563eb', borderRadius: 6, padding: '2px 10px', fontSize: 12, fontWeight: 600 }}>AI Guardrails Enabled</span>
        </div>
        <p style={{ color: '#666', margin: 0, fontSize: 14 }}>Upload a document or paste text, run evaluation, detect hallucinations. Guardrails auto-fire when metrics breach safety thresholds.</p>
      </div>

      <div style={cardStyle}>
        <h2 style={sectionTitle}>Step 1 — Add Document</h2>
        <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
          <button onClick={() => setInputMode('file')} style={{ ...tabBtn, background: inputMode === 'file' ? '#2563eb' : '#f1f5f9', color: inputMode === 'file' ? 'white' : '#374151' }}>Upload File</button>
          <button onClick={() => setInputMode('text')} style={{ ...tabBtn, background: inputMode === 'text' ? '#2563eb' : '#f1f5f9', color: inputMode === 'text' ? 'white' : '#374151' }}>Paste Text</button>
        </div>

        {inputMode === 'file' ? (
          <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
            <input type="file" accept=".pdf,.txt" onChange={e => setFile(e.target.files?.[0] || null)} style={{ flex: 1 }} disabled={uploading} />
            <button onClick={handleUpload} disabled={!file || uploading} style={btnStyle(!file || uploading)}>
              {uploading ? 'Uploading...' : 'Upload and Embed'}
            </button>
          </div>
        ) : (
          <div>
            <textarea
              value={pastedText}
              onChange={e => setPastedText(e.target.value)}
              placeholder="Paste your document content here... (articles, reports, any text you want to evaluate)"
              style={{ width: '100%', height: 180, padding: 12, border: '1px solid #e5e7eb', borderRadius: 8, fontSize: 14, fontFamily: 'system-ui', resize: 'vertical', boxSizing: 'border-box' }}
              disabled={uploading}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 8 }}>
              <span style={{ fontSize: 12, color: '#9ca3af' }}>{pastedText.length} characters</span>
              <button onClick={handleUpload} disabled={!pastedText.trim() || uploading} style={btnStyle(!pastedText.trim() || uploading)}>
                {uploading ? 'Processing...' : 'Embed Text'}
              </button>
            </div>
          </div>
        )}

        {uploadResult && !uploading && (
          <div style={successBox}>
            Ready: <strong>{uploadResult.filename}</strong> — {uploadResult.chunks} chunks embedded into pgvector
          </div>
        )}
      </div>

      {uploadResult && (
        <div style={cardStyle}>
          <h2 style={sectionTitle}>Step 2 — Run Evaluation + Guardrails</h2>
          {!evaluating && (
            <>
              <p style={{ color: '#555', marginBottom: 16, fontSize: 14 }}>Gemini embeds context, Groq/Llama auto-generates test questions, scores every answer for faithfulness and relevancy, and runs guardrail checks.</p>
              <button onClick={handleEvaluate} style={btnStyle(false)}>Run Evaluation with Guardrails</button>
            </>
          )}
          {evaluating && <Spinner questions={liveQuestions} />}
        </div>
      )}

      {error && (
        <div style={{ background: '#fef2f2', border: '1px solid #fca5a5', borderRadius: 8, padding: 16, marginBottom: 24, color: '#b91c1c', fontSize: 14 }}>
          <strong>Error:</strong> {error}
        </div>
      )}

      {er && !evaluating && (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div>
              <h2 style={{ margin: 0, fontSize: 18, fontWeight: 600 }}>Evaluation Results</h2>
              <p style={{ margin: '4px 0 0', color: '#666', fontSize: 13 }}>Document: {er.document_name}</p>
            </div>
            <PdfLink runId={er.run_id} />
          </div>

          <AlertBanner alerts={alerts} />

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 24 }}>
            <StatCard label="Avg Faithfulness" value={er.summary.avg_faithfulness} color={sc(er.summary.avg_faithfulness)} threshold="min 0.7" />
            <StatCard label="Avg Relevancy" value={er.summary.avg_relevancy} color={sc(er.summary.avg_relevancy)} threshold="min 0.6" />
            <StatCard label="Hallucinations" value={er.summary.hallucination_count} suffix={`/ ${er.summary.total_questions}`} color={er.summary.hallucination_count > 0 ? '#dc2626' : '#16a34a'} threshold="" />
            <StatCard label="Hallucination Rate" value={Math.round(er.summary.hallucination_rate * 100)} suffix="%" color={er.summary.hallucination_rate > 0.3 ? '#dc2626' : '#16a34a'} threshold="max 30%" />
          </div>

          <div style={cardStyle}>
            <h2 style={sectionTitle}>Scores per Question</h2>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" /><YAxis domain={[0, 1]} /><Tooltip />
                <Bar dataKey="faithfulness" name="Faithfulness" radius={[4,4,0,0]}>
                  {chartData.map((e, i) => <Cell key={i} fill={e.hallucination ? '#ef4444' : '#3b82f6'} />)}
                </Bar>
                <Bar dataKey="relevancy" name="Relevancy" fill="#10b981" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
            <p style={{ fontSize: 12, color: '#999', marginTop: 8 }}>Red = hallucination detected | Blue = faithfulness | Green = relevancy</p>
          </div>

          <div style={cardStyle}>
            <h2 style={sectionTitle}>Detailed Results</h2>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14, tableLayout: 'fixed' }}>
              <colgroup>
                <col style={{ width: '4%' }} />
                <col style={{ width: '42%' }} />
                <col style={{ width: '18%' }} />
                <col style={{ width: '18%' }} />
                <col style={{ width: '18%' }} />
              </colgroup>
              <thead>
                <tr style={{ background: '#f8fafc' }}>
                  <th style={th}>#</th>
                  <th style={th}>Question & Answer</th>
                  <th style={{ ...th, textAlign: 'center' }}>Faithfulness</th>
                  <th style={{ ...th, textAlign: 'center' }}>Relevancy</th>
                  <th style={{ ...th, textAlign: 'center' }}>Hallucination</th>
                </tr>
              </thead>
              <tbody>
                {er.results.map((r: QuestionResult, i: number) => (
                  <tr key={i} style={{ background: r.is_hallucination ? '#fef2f2' : 'white', borderBottom: '1px solid #f0f0f0' }}>
                    <td style={td}>{i + 1}</td>
                    <td style={{ ...td, wordWrap: 'break-word', overflowWrap: 'break-word' }}>
                      <div style={{ fontWeight: 600, color: '#111', marginBottom: 4, lineHeight: 1.5 }}>{r.question}</div>
                      <div style={{ color: '#666', fontSize: 12, lineHeight: 1.5 }}>{r.answer.slice(0, 150)}{r.answer.length > 150 ? '...' : ''}</div>
                    </td>
                    <td style={{ ...td, textAlign: 'center' }}><Badge score={r.faithfulness_score} /></td>
                    <td style={{ ...td, textAlign: 'center' }}><Badge score={r.relevancy_score} /></td>
                    <td style={{ ...td, textAlign: 'center' }}>
                      {r.is_hallucination
                        ? <span style={flag('#dc2626', '#fef2f2')}>YES</span>
                        : <span style={flag('#16a34a', '#f0fdf4')}>NO</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

function PdfLink({ runId }: { runId: number }) {
  const url = 'http://127.0.0.1:8000/api/reports/pdf/' + runId;
  return (
    <a href={url} target="_blank" rel="noreferrer"
      style={{ background: '#7c3aed', color: 'white', padding: '10px 20px', borderRadius: 8, textDecoration: 'none', fontWeight: 600, fontSize: 14 }}>
      Download PDF Report
    </a>
  );
}

function StatCard({ label, value, color, suffix = '', threshold }: any) {
  return (
    <div style={{ background: 'white', border: '1px solid #e5e7eb', borderRadius: 12, padding: 20, textAlign: 'center' }}>
      <div style={{ fontSize: 30, fontWeight: 700, color }}>{value}{suffix}</div>
      <div style={{ fontSize: 13, color: '#666', marginTop: 4 }}>{label}</div>
      {threshold && <div style={{ fontSize: 11, color: '#9ca3af', marginTop: 4 }}>Guardrail: {threshold}</div>}
    </div>
  );
}

function Badge({ score }: { score: number }) {
  const color = sc(score);
  return <span style={{ background: color + '20', color, borderRadius: 6, padding: '2px 10px', fontWeight: 600, fontSize: 13 }}>{score.toFixed(2)}</span>;
}

function sc(score: number) {
  if (score >= 0.8) return '#16a34a';
  if (score >= 0.5) return '#d97706';
  return '#dc2626';
}
function flag(color: string, bg: string) {
  return { background: bg, color, borderRadius: 6, padding: '2px 10px', fontWeight: 600, fontSize: 13 };
}
const cardStyle: React.CSSProperties = { background: 'white', border: '1px solid #e5e7eb', borderRadius: 12, padding: 24, marginBottom: 24 };
const sectionTitle: React.CSSProperties = { fontSize: 16, fontWeight: 600, margin: '0 0 16px 0', color: '#111' };
const successBox: React.CSSProperties = { marginTop: 16, background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: 8, padding: 12, color: '#15803d' };
const btnStyle = (disabled: boolean): React.CSSProperties => ({ background: disabled ? '#9ca3af' : '#2563eb', color: 'white', border: 'none', borderRadius: 8, padding: '10px 20px', fontSize: 14, fontWeight: 600, cursor: disabled ? 'not-allowed' : 'pointer' });
const tabBtn: React.CSSProperties = { border: 'none', borderRadius: 6, padding: '6px 16px', fontSize: 13, fontWeight: 600, cursor: 'pointer' };
const th: React.CSSProperties = { padding: '10px 12px', textAlign: 'left', fontWeight: 600, color: '#374151', borderBottom: '1px solid #e5e7eb' };
const td: React.CSSProperties = { padding: '12px 12px', verticalAlign: 'top' };

export default App;
