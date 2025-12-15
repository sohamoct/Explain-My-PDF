"""
UNIVERSAL PDF RAG APPLICATION - BACKEND
========================================

INSTALLATION:
------------
pip install fastapi uvicorn pypdf numpy google-genai pydantic python-dotenv

SETUP:
------
1. Set your Google API Key:
   export GOOGLE_API_KEY="your-api-key-here"

2. Start the server:
   uvicorn main:app --reload

3. Upload any PDF and start asking questions!

FEATURES:
---------
- Upload any PDF document
- Ask questions about the uploaded PDF
- Get AI-powered answers with source citations
- Multiple document support
- No pre-indexing required

API ENDPOINTS:
-------------
- POST /upload - Upload a PDF file
- POST /query - Ask questions about uploaded documents
- GET /documents - List all uploaded documents
- DELETE /documents/{doc_id} - Delete a document
- GET /health - Check server status
"""

import os
import hashlib
import pickle
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
import google.genai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

UPLOAD_DIR = "uploads"
INDEX_DIR = "indexes"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 3

# Create directories
Path(UPLOAD_DIR).mkdir(exist_ok=True)
Path(INDEX_DIR).mkdir(exist_ok=True)

# ============================================================================
# INITIALIZE FASTAPI APP
# ============================================================================

app = FastAPI(title="Universal PDF RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class QueryRequest(BaseModel):
    question: str
    document_id: Optional[str] = None  # If None, search across all documents

class Source(BaseModel):
    page: int
    text: str
    document_name: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]

class Document(BaseModel):
    id: str
    name: str
    pages: int
    upload_date: str
    size_kb: int

class UploadResponse(BaseModel):
    document_id: str
    name: str
    pages: int
    message: str

# ============================================================================
# IN-MEMORY STORAGE
# ============================================================================

documents_store = {}  # {doc_id: {name, embeddings, chunks, pages}}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_api_key():
    """Get API key from environment."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY not configured")
    return api_key

def generate_doc_id(filename: str, content: bytes) -> str:
    """Generate unique document ID from filename and content hash."""
    content_hash = hashlib.md5(content).hexdigest()[:8]
    return f"{Path(filename).stem}_{content_hash}"

def extract_text_from_pdf(pdf_content: bytes) -> List[Dict[str, Any]]:
    """Extract text from PDF bytes."""
    from io import BytesIO
    reader = PdfReader(BytesIO(pdf_content))
    pages_data = []
    
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text.strip():
            pages_data.append({
                "page": page_num,
                "text": text
            })
    
    return pages_data

def create_chunks(pages_data: List[Dict[str, Any]], 
                  chunk_size: int = CHUNK_SIZE, 
                  overlap: int = CHUNK_OVERLAP) -> List[Dict[str, Any]]:
    """Split text into overlapping chunks."""
    chunks = []
    
    for page_data in pages_data:
        text = page_data["text"]
        page_num = page_data["page"]
        
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "page": page_num
                })
            
            start += chunk_size - overlap
    
    return chunks

def get_embeddings(texts: List[str], api_key: str) -> np.ndarray:
    """Generate embeddings using Gemini."""
    client = genai.Client(api_key=api_key)
    embeddings = []
    
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        
        for text in batch:
            response = client.models.embed_content(
                model="models/text-embedding-004",
                contents=text
            )
            embeddings.append(response.embeddings[0].values)
    
    return np.array(embeddings)

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Calculate cosine similarity."""
    a_norm = a / np.linalg.norm(a, axis=1, keepdims=True)
    b_norm = b / np.linalg.norm(b, axis=1, keepdims=True)
    return np.dot(a_norm, b_norm.T)

def retrieve_relevant_chunks(query: str, 
                            document_ids: List[str],
                            api_key: str, 
                            top_k: int = TOP_K) -> List[Dict[str, Any]]:
    """Retrieve relevant chunks across specified documents."""
    client = genai.Client(api_key=api_key)
    
    # Get query embedding
    query_response = client.models.embed_content(
        model="models/text-embedding-004",
        contents=query
    )
    query_embedding = np.array([query_response.embeddings[0].values])
    
    # Collect all chunks and embeddings from specified documents
    all_chunks = []
    all_embeddings = []
    
    for doc_id in document_ids:
        if doc_id in documents_store:
            doc = documents_store[doc_id]
            for i, chunk in enumerate(doc["chunks"]):
                all_chunks.append({
                    **chunk,
                    "document_id": doc_id,
                    "document_name": doc["name"],
                    "embedding_idx": len(all_embeddings)
                })
                all_embeddings.append(doc["embeddings"][i])
    
    if not all_embeddings:
        return []
    
    embeddings_array = np.array(all_embeddings)
    
    # Calculate similarities
    similarities = cosine_similarity(query_embedding, embeddings_array)[0]
    
    # Get top-k indices
    top_indices = np.argsort(similarities)[-top_k:][::-1]
    
    # Return relevant chunks
    relevant_chunks = []
    for idx in top_indices:
        chunk = all_chunks[idx]
        relevant_chunks.append({
            "text": chunk["text"],
            "page": chunk["page"],
            "document_name": chunk["document_name"],
            "score": float(similarities[idx])
        })
    
    return relevant_chunks

def generate_answer(query: str, context_chunks: List[Dict[str, Any]], api_key: str) -> str:
    """Generate answer using Gemini."""
    client = genai.Client(api_key=api_key)
    
    # Prepare context
    context = "\n\n".join([
        f"[Document: {chunk['document_name']} - Page {chunk['page']}]\n{chunk['text']}" 
        for chunk in context_chunks
    ])
    
    # Create prompt
    prompt = f"""You are an expert assistant that answers questions based on provided documents.
Use the following context to answer the question accurately.

Context:
{context}

Question: {query}

Instructions:
- Answer based ONLY on the provided context
- If the answer is not in the context, say "I don't have enough information to answer this question."
- Be clear, concise, and specific
- Cite which document the information comes from when relevant

Answer:"""
    
    # Generate response
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    
    return response.text

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Universal PDF RAG API",
        "version": "2.0",
        "endpoints": {
            "/upload": "POST - Upload a PDF file",
            "/query": "POST - Ask questions about documents",
            "/documents": "GET - List all documents",
            "/documents/{doc_id}": "DELETE - Delete a document",
            "/health": "GET - Health check"
        }
    }

@app.get("/health")
def health():
    """Health check."""
    return {
        "status": "healthy",
        "documents_loaded": len(documents_store),
        "api_key_configured": os.getenv("GOOGLE_API_KEY") is not None
    }

@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and index a PDF document."""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Read file content
        content = await file.read()
        
        # Generate document ID
        doc_id = generate_doc_id(file.filename, content)
        
        # Check if already exists
        if doc_id in documents_store:
            return UploadResponse(
                document_id=doc_id,
                name=file.filename,
                pages=documents_store[doc_id]["pages"],
                message="Document already exists (loaded from cache)"
            )
        
        # Extract text
        pages_data = extract_text_from_pdf(content)
        
        if not pages_data:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")
        
        # Create chunks
        chunks = create_chunks(pages_data)
        
        # Generate embeddings
        api_key = get_api_key()
        chunk_texts = [chunk["text"] for chunk in chunks]
        embeddings = get_embeddings(chunk_texts, api_key)
        
        # Store document
        documents_store[doc_id] = {
            "name": file.filename,
            "chunks": chunks,
            "embeddings": embeddings,
            "pages": len(pages_data),
            "upload_date": datetime.now().isoformat(),
            "size_kb": len(content) // 1024
        }
        
        return UploadResponse(
            document_id=doc_id,
            name=file.filename,
            pages=len(pages_data),
            message="Document uploaded and indexed successfully"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@app.get("/documents", response_model=List[Document])
def list_documents():
    """List all uploaded documents."""
    docs = []
    for doc_id, doc_data in documents_store.items():
        docs.append(Document(
            id=doc_id,
            name=doc_data["name"],
            pages=doc_data["pages"],
            upload_date=doc_data["upload_date"],
            size_kb=doc_data["size_kb"]
        ))
    return docs

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    """Delete a document."""
    if doc_id not in documents_store:
        raise HTTPException(status_code=404, detail="Document not found")
    
    doc_name = documents_store[doc_id]["name"]
    del documents_store[doc_id]
    
    return {
        "message": f"Document '{doc_name}' deleted successfully",
        "document_id": doc_id
    }

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query uploaded documents."""
    if not documents_store:
        raise HTTPException(
            status_code=400,
            detail="No documents uploaded. Please upload a PDF first."
        )
    
    api_key = get_api_key()
    
    try:
        # Determine which documents to search
        if request.document_id:
            if request.document_id not in documents_store:
                raise HTTPException(status_code=404, detail="Document not found")
            doc_ids = [request.document_id]
        else:
            doc_ids = list(documents_store.keys())
        
        # Retrieve relevant chunks
        relevant_chunks = retrieve_relevant_chunks(
            request.question,
            doc_ids,
            api_key,
            TOP_K
        )
        
        if not relevant_chunks:
            return QueryResponse(
                answer="I couldn't find relevant information in the uploaded documents.",
                sources=[]
            )
        
        # Generate answer
        answer = generate_answer(request.question, relevant_chunks, api_key)
        
        # Format sources
        sources = [
            Source(
                page=chunk["page"],
                text=chunk["text"][:300] + "...",
                document_name=chunk["document_name"]
            )
            for chunk in relevant_chunks
        ]
        
        return QueryResponse(answer=answer, sources=sources)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Universal PDF RAG Application - Backend")
    print("="*60)
    print("\nStart the server with:")
    print("  uvicorn main:app --reload")
    print("\nOr use:")
    print("  python -m uvicorn main:app --reload")
    print("="*60 + "\n")