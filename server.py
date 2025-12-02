"""
Personal AI Server
==================
FastAPI server providing the AI chat interface and knowledge base API.
"""

import asyncio
from pathlib import Path
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

import config
from ai_engine import get_ai
from knowledge_base import create_knowledge_base, add_file_to_knowledge


# Global instances
knowledge_base = None


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = None
    stream: Optional[bool] = True


class KnowledgeAdd(BaseModel):
    content: str
    metadata: Optional[dict] = None


class ChatResponse(BaseModel):
    response: str
    status: str = "success"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize AI and knowledge base on startup."""
    global knowledge_base
    
    print("\n" + "="*50)
    print(f"🤖 Starting {config.AI_NAME} Personal AI")
    print("="*50)
    
    # Initialize knowledge base
    if config.ENABLE_KNOWLEDGE_BASE:
        knowledge_base = create_knowledge_base()
        get_ai().set_knowledge_base(knowledge_base)
    
    # Load the AI model
    get_ai().load_model()
    
    print("\n" + "="*50)
    print(f"🌐 Server ready at http://{config.HOST}:{config.PORT}")
    print("="*50 + "\n")
    
    yield
    
    print("\n👋 Shutting down Personal AI...")


# Create FastAPI app
app = FastAPI(
    title=f"{config.AI_NAME} Personal AI",
    description="Your personal AI assistant running locally",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# Chat Endpoints
# ============================================

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Send a message and get a response."""
    ai = get_ai()
    
    if not ai.model_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded yet")
    
    history = [{"role": m.role, "content": m.content} for m in (request.history or [])]
    
    if request.stream:
        async def generate():
            for token in ai.generate_stream(
                user_message=request.message,
                conversation_history=history,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            ):
                yield f"data: {token}\n\n"
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
    else:
        response = ai.generate(
            user_message=request.message,
            conversation_history=history,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
        return ChatResponse(response=response)


@app.get("/api/status")
async def get_status():
    """Get the AI status."""
    ai = get_ai()
    return {
        "name": config.AI_NAME,
        "model_loaded": ai.model_loaded,
        "knowledge_base_enabled": config.ENABLE_KNOWLEDGE_BASE,
        "knowledge_count": len(knowledge_base.list_all()) if knowledge_base else 0,
    }


# ============================================
# Knowledge Base Endpoints
# ============================================

@app.get("/api/knowledge")
async def list_knowledge():
    """List all knowledge base entries."""
    if not knowledge_base:
        raise HTTPException(status_code=400, detail="Knowledge base disabled")
    
    docs = knowledge_base.list_all()
    return {
        "count": len(docs),
        "documents": [
            {
                "id": d["id"],
                "preview": d["content"][:200] + "..." if len(d["content"]) > 200 else d["content"],
                "metadata": d.get("metadata", {}),
            }
            for d in docs
        ]
    }


@app.post("/api/knowledge")
async def add_knowledge(data: KnowledgeAdd):
    """Add text to the knowledge base."""
    if not knowledge_base:
        raise HTTPException(status_code=400, detail="Knowledge base disabled")
    
    doc_id = knowledge_base.add(data.content, data.metadata)
    return {"status": "success", "id": doc_id}


@app.post("/api/knowledge/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    """Upload a file to the knowledge base."""
    if not knowledge_base:
        raise HTTPException(status_code=400, detail="Knowledge base disabled")
    
    # Save uploaded file temporarily
    temp_dir = config.DATA_DIR / "uploads"
    temp_dir.mkdir(exist_ok=True)
    temp_path = temp_dir / file.filename
    
    try:
        content = await file.read()
        temp_path.write_bytes(content)
        
        doc_id = add_file_to_knowledge(knowledge_base, temp_path)
        
        if doc_id:
            return {"status": "success", "id": doc_id, "filename": file.filename}
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")
    finally:
        if temp_path.exists():
            temp_path.unlink()


@app.delete("/api/knowledge/{doc_id}")
async def delete_knowledge(doc_id: str):
    """Delete a knowledge base entry."""
    if not knowledge_base:
        raise HTTPException(status_code=400, detail="Knowledge base disabled")
    
    success = knowledge_base.delete(doc_id)
    if success:
        return {"status": "success"}
    else:
        raise HTTPException(status_code=404, detail="Document not found")


@app.post("/api/knowledge/search")
async def search_knowledge(query: dict):
    """Search the knowledge base."""
    if not knowledge_base:
        raise HTTPException(status_code=400, detail="Knowledge base disabled")
    
    results = knowledge_base.search(query.get("query", ""), top_k=query.get("top_k", 5))
    return {"results": results}


# ============================================
# Frontend Serving
# ============================================

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main chat interface."""
    frontend_path = Path(__file__).parent / "frontend" / "index.html"
    if frontend_path.exists():
        return frontend_path.read_text(encoding="utf-8")
    else:
        return """
        <html>
            <body>
                <h1>Personal AI</h1>
                <p>Frontend not found. Please ensure frontend/index.html exists.</p>
            </body>
        </html>
        """


# Mount static files if they exist
static_path = Path(__file__).parent / "frontend" / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


def run_server():
    """Run the server."""
    uvicorn.run(
        "server:app",
        host=config.HOST,
        port=config.PORT,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    run_server()

