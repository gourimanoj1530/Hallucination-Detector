import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_questions(context_text: str, num_questions: int = 10) -> list[str]:
    """Generate adversarial test questions from document content."""

    prompt = ChatPromptTemplate.from_template("""
You are an expert at creating test questions to evaluate AI systems for hallucinations.

Given the following document content, generate {num_questions} questions.
Mix these types:
- Factual questions directly answerable from the text
- Tricky questions where the answer is partially in the text  
- Questions about details NOT in the text (to catch hallucinations)

Return ONLY a JSON array of question strings. No explanation, no markdown, just the array.
Example: ["Question 1?", "Question 2?", "Question 3?"]

Document content:
{context}
""")

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({
        "context": context_text[:3000],
        "num_questions": num_questions
    })

    # Clean and parse JSON
    result = result.strip()
    if result.startswith("```"):
        result = result.split("```")[1]
        if result.startswith("json"):
            result = result[4:]
    result = result.strip()

    questions = json.loads(result)
    print(f">>> Generated {len(questions)} questions")
    return questions


def score_faithfulness(question: str, answer: str, context: str) -> float:
    """Score how faithful the answer is to the source context (0.0 to 1.0)."""

    prompt = ChatPromptTemplate.from_template("""
You are evaluating whether an AI answer is faithful to its source document.

Faithfulness means: every claim in the answer must be supported by the context.
Score from 0.0 (completely made up) to 1.0 (perfectly faithful).

Question: {question}
Answer: {answer}
Source context: {context}

Reply with ONLY a decimal number between 0.0 and 1.0. Nothing else.
""")

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({
        "question": question,
        "answer": answer,
        "context": context[:2000]
    })

    try:
        score = float(result.strip())
        return round(min(max(score, 0.0), 1.0), 2)
    except:
        return 0.5


def score_relevancy(question: str, answer: str) -> float:
    """Score how relevant the answer is to the question (0.0 to 1.0)."""

    prompt = ChatPromptTemplate.from_template("""
You are evaluating whether an AI answer actually addresses the question asked.

Relevancy means: the answer directly responds to what was asked.
Score from 0.0 (completely off-topic) to 1.0 (perfectly relevant).

Question: {question}
Answer: {answer}

Reply with ONLY a decimal number between 0.0 and 1.0. Nothing else.
""")

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({
        "question": question,
        "answer": answer
    })

    try:
        score = float(result.strip())
        return round(min(max(score, 0.0), 1.0), 2)
    except:
        return 0.5


def detect_hallucination(question: str, answer: str, context: str) -> bool:
    """Binary hallucination flag - True if answer contradicts the source."""

    prompt = ChatPromptTemplate.from_template("""
You are a hallucination detector for AI systems.

Determine if the AI answer contains any claims that are:
- Directly contradicted by the source context, OR
- Stated as fact but completely absent from the source context

Question: {question}
Answer: {answer}  
Source context: {context}

Reply with ONLY "YES" if there is a hallucination, or "NO" if the answer is grounded.
""")

    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({
        "question": question,
        "answer": answer,
        "context": context[:2000]
    })

    return result.strip().upper() == "YES"


def run_full_evaluation(context_text: str, collection_name: str, progress_callback=None) -> dict:
    """Run the complete evaluation pipeline on a document."""
    from .rag_service import answer_question

    questions = generate_questions(context_text)
    results = []
    hallucination_count = 0

    for i, question in enumerate(questions):
        print(f">>> Evaluating: {question[:60]}...")
        if progress_callback:
            progress_callback(i + 1, len(questions), question)

        qa_result = answer_question(question, collection_name)
        answer = qa_result["answer"]
        context = qa_result["context"]

        faithfulness = score_faithfulness(question, answer, context)
        relevancy = score_relevancy(question, answer)
        is_hallucination = detect_hallucination(question, answer, context)

        if is_hallucination:
            hallucination_count += 1

        results.append({
            "question": question,
            "answer": answer,
            "context": context,
            "faithfulness_score": faithfulness,
            "relevancy_score": relevancy,
            "is_hallucination": is_hallucination
        })

    avg_faithfulness = round(sum(r["faithfulness_score"] for r in results) / len(results), 2)
    avg_relevancy = round(sum(r["relevancy_score"] for r in results) / len(results), 2)

    return {
        "results": results,
        "summary": {
            "total_questions": len(results),
            "avg_faithfulness": avg_faithfulness,
            "avg_relevancy": avg_relevancy,
            "hallucination_count": hallucination_count,
            "hallucination_rate": round(hallucination_count / len(results), 2)
        }
    }