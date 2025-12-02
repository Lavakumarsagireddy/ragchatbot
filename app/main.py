from fastapi import FastAPI, UploadFile, File
from io import BytesIO
from fastapi.middleware.cors import CORSMiddleware
from azure_blob import upload_to_blob
from chunker import extract_pdf_text, extract_docx_text, chunk_text
from azure_embeddings import get_embedding
from azure_search import create_index,set_index, upload_documents, search_query
from models import AskRequest
from utils import generate_id
from openai import AzureOpenAI
from config import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_API_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT_NAME,
    AZURE_OPENAI_VERSION,
)
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     # or ["http://localhost:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Chat/Completion client
chat_client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    azure_endpoint=AZURE_OPENAI_API_ENDPOINT,
    api_version=AZURE_OPENAI_VERSION,
)
# -----------------------------------------------------
# 0) Create index only if not exists
# -----------------------------------------------------
@app.post("/create-index")
async def create_index_api(payload: dict):

    index_name = payload.get("index_name")

    if not index_name:
        return {"error": "index_name required"}

    result = create_index(index_name)

    if result["exists"]:
        # Index already exists, so just set it
        set_index(index_name)
        return {
            "status": "success",
            "message": f"Index '{index_name}' already exists. Using existing index."
        }
    else:
        # New index created, set it
        set_index(index_name)
        return {
            "status": "success",
            "message": f"Index '{index_name}' created successfully."
        }

# ---------------------------------------------------------
# 0b) Set index endpoint (for switching chats)
# ---------------------------------------------------------
@app.post("/set-index")
async def set_index_api(payload: dict):

    index_name = payload.get("index_name")

    if not index_name:
        return {"error": "index_name required"}

    try:
        set_index(index_name)
        return {
            "status": "success",
            "message": f"Index '{index_name}' set successfully."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to set index: {str(e)}"
        }

# ---------------------------
# 1. UPLOAD ENDPOINT
# ---------------------------
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    # Read raw file content
    content = await file.read()

    # Upload raw file to blob
    blob_url = upload_to_blob(file.filename, content)

    # Extract text depending on file type
    if file.filename.endswith(".pdf"):
        
        pages = extract_pdf_text(BytesIO(content))
    else:
        pages = extract_docx_text(BytesIO(content))

    documents = []

    # Chunk text, embed, and prepare documents for Azure Search
    for p in pages:
        chunks = chunk_text(p["text"])
        for chunk in chunks:
            emb = get_embedding(chunk)
            documents.append({
                "id": generate_id(),
                "content": chunk,
                "page": p["page"],
                "embedding": emb,
            })

    # Upload docs to Azure Cognitive Search
    upload_documents(documents)

    return {
        "message": "File processed and uploaded successfully.",
        "total_chunks": len(documents),
        "blob_url": blob_url
    }
# ---------------------------
# 2. ASK ENDPOINT
# ---------------------------
@app.post("/ask")
async def ask_question(req: AskRequest):

    # 1) Embed user question
    query_emb = get_embedding(req.question)

    # 2) Vector search
    results = search_query(query_emb, req.top_k)

    # Collect chunks + scores + pages
    retrieved = []
    best_score = 0

    for r in results:
        score = r.get("@search.score", 0)
        item = {
            "content": r["content"],
            "page": r["page"],
            "score": score,
        }
        retrieved.append(item)
        best_score = max(best_score, score)

    # 3) If irrelevant → return Not available
    if best_score < 0.15:
        return {
            "answer": "Not available",
            "chunks": retrieved
        }

    # 4) Build context for LLM
    context = "\n\n---\n\n".join([c["content"] for c in retrieved])

    # 5) Ask Azure OpenAI
    messages = [
        {
            "role": "system",
            "content": (
                "You are a RAG assistant. Use ONLY the provided context to answer. "
                "If the answer is not found in context, reply exactly: Not available."
            )
        },
        {
            "role": "user",
            "content": f"CONTEXT:\n{context}\n\nQUESTION:\n{req.question}"
        }
    ]

    response = chat_client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT_NAME,
        messages=messages
    )

    answer = response.choices[0].message.content.strip()

    return {
        "answer": answer,
        "chunks": retrieved
    }

