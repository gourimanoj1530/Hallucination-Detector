import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from ..rag_service import load_and_chunk_document, store_embeddings

router = APIRouter()

UPLOAD_DIR = "uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/")
async def upload_document(file: UploadFile = File(...)):
    """Upload a PDF or text file and embed it into pgvector."""

    if not file.filename.endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files allowed")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    file_type = "pdf" if file.filename.endswith(".pdf") else "txt"
    collection_name = file.filename.replace(".", "_").replace(" ", "_").lower()


    try:
        chunks = load_and_chunk_document(file_path, file_type)
        store_embeddings(chunks, collection_name)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

    try:
        chunks = load_and_chunk_document(file_path, file_type)
        store_embeddings(chunks, collection_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "message": "Document uploaded and embedded successfully",
        "filename": file.filename,
        "collection_name": collection_name,
        "chunks": len(chunks)
    }


@router.get("/health")
def upload_health():
    return {"status": "upload router ok"}