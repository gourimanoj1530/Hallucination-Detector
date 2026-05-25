# LLM Hallucination Detector & Eval Dashboard

A full-stack AI quality assurance platform that automatically tests RAG-based systems for hallucinations, scores every answer using industry-standard metrics, and presents results in a live dashboard — giving teams confidence before deploying AI to production.

---

## What it does

When a company deploys an AI chatbot or RAG system, how do they know it's telling the truth? LLMs can confidently produce wrong answers — called hallucinations. This tool is the testing lab for that problem.

You upload any document, and the system:
1. Chunks and embeds it into a vector database
2. Automatically generates adversarial test questions
3. Queries the RAG system with each question
4. Scores every answer for faithfulness, relevancy, and hallucination
5. Fires guardrail alerts if metrics drop below safe thresholds
6. Displays everything in a live dashboard with charts and a downloadable PDF report

---

## The 3 scores that matter

| Metric | What it measures |
|--------|-----------------|
| **Faithfulness** | Did the answer stick to the source document, or did it make things up? |
| **Answer Relevancy** | Did it actually answer what was asked, or go off-topic? |
| **Hallucination Flag** | Binary yes/no — does the answer contradict or fabricate beyond the source? |

A faithfulness score of 0.91 = production ready. A score of 0.54 = the system is hallucinating 46% of the time.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| RAG Pipeline | LangChain + pgvector |
| Embeddings | Gemini API (gemini-embedding-001) |
| LLM Inference | Groq API (llama-3.1-8b-instant) |
| Frontend | React + TypeScript + Recharts |
| Database | PostgreSQL + pgvector |
| PDF Reports | ReportLab |
| Deployment | Docker Compose |

---

## Features

- **PDF upload or text paste** — upload any PDF or paste content directly
- **Automatic question generation** — Groq/Llama generates 10 adversarial test questions per document
- **Live question feed** — questions appear on screen as they are generated so you know the system is working
- **Three-metric scoring** — faithfulness, answer relevancy, and binary hallucination flag per question
- **AI guardrails** — configurable thresholds that auto-fire CRITICAL or WARNING alerts when metrics breach safe levels
- **Visual dashboard** — bar charts per question, summary stat cards, red/green hallucination flags in results table
- **PDF report export** — one-click downloadable report readable by non-technical stakeholders
- **Full audit trail** — every evaluation run, every score, and every alert stored in PostgreSQL

---

## Guardrail Thresholds

| Metric | Safe Threshold | Alert Level |
|--------|---------------|-------------|
| Faithfulness | >= 0.7 | WARNING below 0.7, CRITICAL below 0.5 |
| Answer Relevancy | >= 0.6 | WARNING below 0.6, CRITICAL below 0.4 |
| Hallucination Rate | <= 30% | WARNING above 30%, CRITICAL above 50% |

---

## Project Structure

```
hallucination-detector/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app entry point
│   │   ├── database.py           # SQLAlchemy setup
│   │   ├── models.py             # DB models
│   │   ├── rag_service.py        # RAG pipeline (embed, retrieve, answer)
│   │   ├── scoring_service.py    # Faithfulness, relevancy, hallucination scoring
│   │   ├── guardrails_service.py # Threshold checks and alert generation
│   │   └── routers/
│   │       ├── upload.py         # Document upload endpoint
│   │       ├── evaluate.py       # Evaluation pipeline endpoint
│   │       ├── reports.py        # PDF report generation
│   │       └── guardrails.py     # Guardrail alerts endpoints
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── App.tsx               # Main dashboard UI
│       ├── api.ts                # API service functions
│       └── types.ts              # TypeScript type definitions
├── docker-compose.yml            # PostgreSQL + pgvector container
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker Desktop
- Gemini API key — [aistudio.google.com](https://aistudio.google.com)
- Groq API key — [console.groq.com](https://console.groq.com)

### 1. Clone the repository

```bash
git clone https://github.com/gourimanoj1530/Hallucination-Detector.git
cd Hallucination-Detector
```

### 2. Start the database

```bash
docker compose up -d
```

### 3. Set up the backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

Create a `.env` file in the `backend/` folder:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=postgresql://admin:secret@127.0.0.1:5434/hallucination_db
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`
Interactive API docs at `http://127.0.0.1:8000/docs`

### 4. Set up the frontend

```bash
cd frontend
npm install
npm start
```

The dashboard will open at `http://localhost:3000`

---

## How to use it

1. Open `http://localhost:3000`
2. Upload a PDF or paste document text in Step 1
3. Click **Upload and Embed** — the document is chunked and stored in pgvector
4. Click **Run Evaluation with Guardrails**
5. Watch the live question feed as Llama generates test questions
6. View scores, hallucination flags, and guardrail alerts in the dashboard
7. Click **Download PDF Report** for a shareable audit report

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload/` | Upload and embed a document |
| POST | `/api/evaluate/` | Run full hallucination evaluation |
| POST | `/api/evaluate/questions` | Generate questions only |
| GET | `/api/evaluate/runs` | Get all evaluation runs |
| GET | `/api/evaluate/runs/{id}` | Get results for a specific run |
| GET | `/api/reports/pdf/{id}` | Download PDF report |
| GET | `/api/guardrails/alerts` | Get all guardrail alerts |
| GET | `/api/guardrails/thresholds` | Get current thresholds |

---

## Why this project matters

This project directly implements the quality and governance requirements that production AI teams care about:

- **Validate AI outputs** for correctness, safety, and relevance
- **Flag hallucinations early** before they reach users
- **Implement monitoring and guardrails** to support auditability
- **Design continuous test automation** for AI-enabled features

Most developers build with AI. This project builds the infrastructure to make AI trustworthy.

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `GOOGLE_API_KEY` | Gemini API key for document embeddings |
| `GROQ_API_KEY` | Groq API key for LLM inference |
| `DATABASE_URL` | PostgreSQL connection string |

Never commit your `.env` file. It is excluded by `.gitignore`.

---
