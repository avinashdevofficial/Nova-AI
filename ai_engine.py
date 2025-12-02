"""
Personal AI Engine
==================
Core AI inference engine using GPT4All for CPU-optimized inference.
Works on Windows without needing Visual Studio or GPU!
"""

import os
import sys
from pathlib import Path
from typing import Optional, Generator
import threading

# Suppress warnings
os.environ["TOKENIZERS_PARALLELISM"] = "false"

from gpt4all import GPT4All
import config


class PersonalAI:
    """
    Personal AI Assistant Engine
    
    Uses GPT4All for fast CPU inference without GPU requirement.
    Pre-built binaries for Windows - no compilation needed!
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Singleton pattern to ensure only one model instance."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self.model: Optional[GPT4All] = None
        self.model_loaded = False
        self.knowledge_base = None
        self._initialized = True
        
    def load_model(self) -> bool:
        """Load the language model for inference."""
        model_path = Path(config.MODEL_PATH)
        models_dir = model_path.parent
        model_name = model_path.name
        
        # Check if model exists
        if not model_path.exists():
            # Check for any .gguf files
            gguf_files = list(models_dir.glob("*.gguf")) if models_dir.exists() else []
            if gguf_files:
                model_path = gguf_files[0]
                model_name = model_path.name
                print(f"📌 Found model: {model_name}")
            else:
                print(f"\n❌ Model not found at: {model_path}")
                print("\n📥 Please download a model first. Run: python download_model.py")
                return False
        
        print(f"\n🔄 Loading model: {model_name}")
        print(f"   This may take a moment...")
        
        try:
            self.model = GPT4All(
                model_name=model_name,
                model_path=str(models_dir),
                n_threads=config.N_THREADS,
                allow_download=False,
            )
            self.model_loaded = True
            print(f"✅ Model loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            return False
    
    def set_knowledge_base(self, kb):
        """Attach a knowledge base for context enhancement."""
        self.knowledge_base = kb
        print("📚 Knowledge base connected")
    
    def _build_system_prompt(self, user_message: str) -> str:
        """Build the system prompt with knowledge context."""
        
        # Get relevant knowledge if available
        knowledge_context = ""
        if self.knowledge_base and config.ENABLE_KNOWLEDGE_BASE:
            relevant_docs = self.knowledge_base.search(user_message, top_k=3)
            if relevant_docs:
                knowledge_context = "\n\nRelevant information from your knowledge base:\n"
                for doc in relevant_docs:
                    content = doc['content']
                    knowledge_context += f"- {content[:500]}...\n" if len(content) > 500 else f"- {content}\n"
        
        # Build system prompt
        system_prompt = config.SYSTEM_PROMPT.format(knowledge_context=knowledge_context)
        return system_prompt
    
    def generate(
        self,
        user_message: str,
        conversation_history: list = None,
        max_tokens: int = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> str:
        """
        Generate a response to the user message.
        
        Args:
            user_message: The user's input message
            conversation_history: List of previous messages
            max_tokens: Maximum tokens to generate
            temperature: Creativity level (0.0-1.0)
            top_p: Nucleus sampling parameter
            
        Returns:
            The AI's response text
        """
        if not self.model_loaded:
            return "❌ Model not loaded. Please wait for initialization."
        
        system_prompt = self._build_system_prompt(user_message)
        max_tokens = max_tokens or config.MAX_TOKENS
        
        # Build messages for chat
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-6:]:  # Keep last 6 messages
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
        
        # Add current message
        messages.append({"role": "user", "content": user_message})
        
        try:
            with self.model.chat_session(system_prompt=system_prompt):
                response = self.model.generate(
                    user_message,
                    max_tokens=max_tokens,
                    temp=temperature,
                    top_p=top_p,
                )
            return response.strip()
            
        except Exception as e:
            return f"❌ Generation error: {str(e)}"
    
    def generate_stream(
        self,
        user_message: str,
        conversation_history: list = None,
        max_tokens: int = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> Generator[str, None, None]:
        """
        Generate a streaming response.
        
        Yields tokens as they are generated for real-time display.
        """
        if not self.model_loaded:
            yield "❌ Model not loaded. Please wait for initialization."
            return
        
        system_prompt = self._build_system_prompt(user_message)
        max_tokens = max_tokens or config.MAX_TOKENS
        
        try:
            with self.model.chat_session(system_prompt=system_prompt):
                # Add history context to the prompt if available
                context = ""
                if conversation_history:
                    for msg in conversation_history[-4:]:
                        role = "User" if msg.get("role") == "user" else "Assistant"
                        context += f"{role}: {msg.get('content', '')}\n"
                    if context:
                        context = f"Previous conversation:\n{context}\n"
                
                full_prompt = f"{context}User: {user_message}" if context else user_message
                
                for token in self.model.generate(
                    full_prompt,
                    max_tokens=max_tokens,
                    temp=temperature,
                    top_p=top_p,
                    streaming=True,
                ):
                    yield token
                
        except Exception as e:
            yield f"\n❌ Generation error: {str(e)}"


# Global instance
ai = PersonalAI()


def get_ai() -> PersonalAI:
    """Get the global AI instance."""
    return ai
