"""
Personal AI Configuration
=========================
Edit these settings to customize your AI assistant.
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_DB_PATH = DATA_DIR / "knowledge_db"

# Create directories if they don't exist
MODELS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# Model Configuration
# -------------------
# Using Orca Mini - a powerful small model that runs great on CPU
MODEL_PATH = os.getenv("MODEL_PATH", str(MODELS_DIR / "orca-mini-3b-gguf2-q4_0.gguf"))

# Model parameters optimized for CPU
CONTEXT_LENGTH = int(os.getenv("CONTEXT_LENGTH", "2048"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "512"))
N_THREADS = int(os.getenv("N_THREADS", "4"))  # Adjust based on your CPU cores

# Server Configuration
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# Knowledge Base Settings
ENABLE_KNOWLEDGE_BASE = os.getenv("ENABLE_KNOWLEDGE_BASE", "true").lower() == "true"

# AI Personality Configuration
# ----------------------------
AI_NAME = os.getenv("AI_NAME", "Nova")
AI_PERSONALITY = os.getenv(
    "AI_PERSONALITY",
    "a helpful, friendly, and knowledgeable personal AI assistant"
)

# System Prompt Template
SYSTEM_PROMPT = f"""You are {AI_NAME}, {AI_PERSONALITY}.

Your capabilities:
- Answer questions on any topic
- Help with coding and technical problems
- Assist with writing and creative tasks
- Provide explanations and tutorials
- Help organize thoughts and plan tasks

Guidelines:
- Be concise but thorough
- If you don't know something, say so honestly
- Be friendly and encouraging
- Provide practical, actionable advice

{{knowledge_context}}
"""
