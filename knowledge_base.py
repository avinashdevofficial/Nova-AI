"""
Personal Knowledge Base
=======================
Store and retrieve your personal knowledge for AI context enhancement.

This allows you to "train" your AI with your own documents, notes, and information
without actually retraining the model - it uses semantic search to find relevant
context and inject it into the AI's responses.
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Optional
import json

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False

import config


class SimpleKnowledgeBase:
    """
    Simple file-based knowledge base for when ChromaDB is not available.
    Uses keyword matching instead of semantic search.
    """
    
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.knowledge_file = self.storage_path / "knowledge.json"
        self.documents: List[Dict] = []
        self._load()
    
    def _load(self):
        """Load existing knowledge from file."""
        if self.knowledge_file.exists():
            with open(self.knowledge_file, "r", encoding="utf-8") as f:
                self.documents = json.load(f)
    
    def _save(self):
        """Save knowledge to file."""
        with open(self.knowledge_file, "w", encoding="utf-8") as f:
            json.dump(self.documents, f, indent=2, ensure_ascii=False)
    
    def add(self, content: str, metadata: Dict = None) -> str:
        """Add a document to the knowledge base."""
        doc_id = hashlib.md5(content.encode()).hexdigest()[:12]
        
        # Check for duplicates
        for doc in self.documents:
            if doc["id"] == doc_id:
                return doc_id
        
        self.documents.append({
            "id": doc_id,
            "content": content,
            "metadata": metadata or {},
        })
        self._save()
        return doc_id
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search using simple keyword matching."""
        query_words = set(query.lower().split())
        scored_docs = []
        
        for doc in self.documents:
            content_words = set(doc["content"].lower().split())
            score = len(query_words & content_words)
            if score > 0:
                scored_docs.append((score, doc))
        
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored_docs[:top_k]]
    
    def delete(self, doc_id: str) -> bool:
        """Delete a document by ID."""
        for i, doc in enumerate(self.documents):
            if doc["id"] == doc_id:
                del self.documents[i]
                self._save()
                return True
        return False
    
    def list_all(self) -> List[Dict]:
        """List all documents."""
        return self.documents
    
    def clear(self):
        """Clear all documents."""
        self.documents = []
        self._save()


class VectorKnowledgeBase:
    """
    Advanced knowledge base using ChromaDB for semantic search.
    This provides much better context retrieval than keyword matching.
    """
    
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize embedding model (small and fast)
        print("📚 Loading embedding model...")
        self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        
        # Initialize ChromaDB
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=str(self.storage_path),
            anonymized_telemetry=False,
        ))
        
        self.collection = self.client.get_or_create_collection(
            name="personal_knowledge",
            metadata={"hnsw:space": "cosine"}
        )
        print(f"✅ Knowledge base ready ({self.collection.count()} documents)")
    
    def add(self, content: str, metadata: Dict = None) -> str:
        """Add a document with semantic embeddings."""
        doc_id = hashlib.md5(content.encode()).hexdigest()[:12]
        
        embedding = self.embedder.encode(content).tolist()
        
        self.collection.upsert(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata or {}],
        )
        
        return doc_id
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Semantic search for relevant documents."""
        if self.collection.count() == 0:
            return []
        
        query_embedding = self.embedder.encode(query).tolist()
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
        )
        
        documents = []
        for i, doc_id in enumerate(results["ids"][0]):
            documents.append({
                "id": doc_id,
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else 0,
            })
        
        return documents
    
    def delete(self, doc_id: str) -> bool:
        """Delete a document."""
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception:
            return False
    
    def list_all(self) -> List[Dict]:
        """List all documents."""
        if self.collection.count() == 0:
            return []
        
        results = self.collection.get()
        documents = []
        for i, doc_id in enumerate(results["ids"]):
            documents.append({
                "id": doc_id,
                "content": results["documents"][i],
                "metadata": results["metadatas"][i] if results["metadatas"] else {},
            })
        return documents
    
    def clear(self):
        """Clear all documents."""
        self.client.delete_collection("personal_knowledge")
        self.collection = self.client.create_collection(
            name="personal_knowledge",
            metadata={"hnsw:space": "cosine"}
        )


def create_knowledge_base(storage_path: Path = None):
    """
    Factory function to create the best available knowledge base.
    """
    storage_path = storage_path or config.KNOWLEDGE_DB_PATH
    
    if CHROMADB_AVAILABLE and EMBEDDINGS_AVAILABLE:
        try:
            return VectorKnowledgeBase(storage_path)
        except Exception as e:
            print(f"⚠️ Vector DB failed, using simple KB: {e}")
            return SimpleKnowledgeBase(storage_path)
    else:
        print("ℹ️ Using simple keyword-based knowledge base")
        return SimpleKnowledgeBase(storage_path)


# Document parsers for different file types
def parse_text_file(file_path: Path) -> str:
    """Parse plain text files."""
    return file_path.read_text(encoding="utf-8")


def parse_pdf(file_path: Path) -> str:
    """Parse PDF files."""
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except ImportError:
        return f"[PDF parsing not available: {file_path.name}]"


def parse_docx(file_path: Path) -> str:
    """Parse Word documents."""
    try:
        import docx2txt
        return docx2txt.process(str(file_path))
    except ImportError:
        return f"[DOCX parsing not available: {file_path.name}]"


def add_file_to_knowledge(kb, file_path: Path) -> Optional[str]:
    """
    Add a file to the knowledge base.
    Supports: .txt, .md, .pdf, .docx
    """
    suffix = file_path.suffix.lower()
    
    parsers = {
        ".txt": parse_text_file,
        ".md": parse_text_file,
        ".py": parse_text_file,
        ".js": parse_text_file,
        ".json": parse_text_file,
        ".pdf": parse_pdf,
        ".docx": parse_docx,
        ".doc": parse_docx,
    }
    
    parser = parsers.get(suffix)
    if not parser:
        return None
    
    try:
        content = parser(file_path)
        if content:
            # Split long documents into chunks
            chunks = chunk_text(content, max_length=1000)
            doc_ids = []
            for i, chunk in enumerate(chunks):
                doc_id = kb.add(
                    content=chunk,
                    metadata={
                        "source": file_path.name,
                        "chunk": i + 1,
                        "total_chunks": len(chunks),
                    }
                )
                doc_ids.append(doc_id)
            return doc_ids[0] if len(doc_ids) == 1 else f"{len(doc_ids)} chunks"
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
    
    return None


def chunk_text(text: str, max_length: int = 1000, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks for better retrieval."""
    if len(text) <= max_length:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + max_length
        
        # Try to break at sentence boundary
        if end < len(text):
            last_period = text.rfind(".", start, end)
            last_newline = text.rfind("\n", start, end)
            break_point = max(last_period, last_newline)
            if break_point > start + max_length // 2:
                end = break_point + 1
        
        chunks.append(text[start:end].strip())
        start = end - overlap
    
    return chunks

