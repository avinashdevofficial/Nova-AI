#!/usr/bin/env python
"""
Personal AI Runner
==================
Start your personal AI assistant with this script.
"""

import sys
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))


def check_requirements():
    """Check if required packages are installed."""
    missing = []
    
    try:
        import gpt4all
    except ImportError:
        missing.append("gpt4all")
    
    try:
        import fastapi
    except ImportError:
        missing.append("fastapi")
    
    try:
        import uvicorn
    except ImportError:
        missing.append("uvicorn")
    
    if missing:
        print("\n❌ Missing required packages:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\n📦 Install with: pip install -r requirements.txt")
        return False
    
    return True


def check_model():
    """Check if a model is downloaded."""
    import config
    
    model_path = Path(config.MODEL_PATH)
    
    if not model_path.exists():
        # Check if any .gguf files exist in models folder
        models_dir = Path(__file__).parent / "models"
        gguf_files = list(models_dir.glob("*.gguf")) if models_dir.exists() else []
        
        if gguf_files:
            # Use the first found model
            print(f"\n📌 Found model: {gguf_files[0].name}")
            config.MODEL_PATH = str(gguf_files[0])
            return True
        
        print("\n❌ No model found!")
        print("   Run: python download_model.py")
        print("   to download a language model first.\n")
        return False
    
    return True


def main():
    print("\n" + "="*60)
    print("  🤖 Personal AI - Starting Up")
    print("="*60)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check model
    if not check_model():
        sys.exit(1)
    
    # Start server
    from server import run_server
    run_server()


if __name__ == "__main__":
    main()
