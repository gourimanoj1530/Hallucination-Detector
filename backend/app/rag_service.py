import os
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.documents import Document

load_dotenv()
print("importing rag_service...")
DATABASE_URL = os.getenv("DATABASE_URL")
CONNECTION_STRING = DATABASE_URL.replace(
    "postgresql://", "postgresql+psycopg2://"
)

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    task_type="retrieval_document"
)

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

prompt = ChatPromptTemplate.from_template("""
Answer the question based only on the following context.
If the answer is not in the context, say "I don't know based on the provided document."

Context: {context}

Question: {question}

Answer:
""")


def load_and_chunk_document(file_path: str, file_type: str = "pdf"):
    if file_type == "pdf":
        import pypdf
        text = ""
        with open(file_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        documents = [Document(page_content=text, metadata={"source": file_path})]
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        documents = [Document(page_content=text, metadata={"source": file_path})]

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)
    print(f">>> Document split into {len(chunks)} chunks")
    return chunks


def store_embeddings(chunks, collection_name: str):
    vectorstore = PGVector.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=collection_name,
        connection=CONNECTION_STRING,
        pre_delete_collection=True
    )
    print(f">>> Stored {len(chunks)} embeddings in pgvector")
    return vectorstore


def get_vectorstore(collection_name: str):
    vectorstore = PGVector(
        embeddings=embeddings,
        collection_name=collection_name,
        connection=CONNECTION_STRING
    )
    return vectorstore


def answer_question(question: str, collection_name: str):
    vectorstore = get_vectorstore(collection_name)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    source_docs = retriever.invoke(question)
    context = " ".join([doc.page_content for doc in source_docs])

    chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    answer = chain.invoke(question)

    return {
        "question": question,
        "answer": answer,
        "context": context
    }