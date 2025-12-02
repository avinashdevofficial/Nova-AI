"""
Model Downloader
================
Downloads a small, CPU-optimized language model for your Personal AI.

Uses GPT4All's model repository for easy downloading.
These models run efficiently on CPU without needing a GPU!
"""

import os
import sys
from pathlib import Path

# GPT4All compatible models - sorted by size (smallest first)
MODELS = {
    "orca-mini": {
        "name": "Orca Mini 3B (Recommended - Smallest)",
        "filename": "orca-mini-3b-gguf2-q4_0.gguf",
        "size_mb": 1900,
        "description": "Fast and small. Best for laptops with limited RAM. ~2GB RAM needed.",
    },
    "phi2": {
        "name": "Microsoft Phi-2 (2.7B)",  
        "filename": "Phi-2-preview.gguf",
        "size_mb": 1600,
        "description": "Great reasoning capability. Very efficient. ~2GB RAM needed.",
    },
    "mistral": {
        "name": "Mistral 7B Instruct (Best Quality)",
        "filename": "mistral-7b-instruct-v0.1.Q4_0.gguf",
        "size_mb": 4100,
        "description": "Highest quality responses. Needs ~5GB RAM.",
    },
    "gpt4all-falcon": {
        "name": "GPT4All Falcon (7B)",
        "filename": "gpt4all-falcon-newbpe-q4_0.gguf",
        "size_mb": 4000,
        "description": "Well-rounded performance. ~5GB RAM needed.",
    },
}

DEFAULT_MODEL = "orca-mini"


def main():
    print("\n" + "="*60)
    print("  🤖 Personal AI - Model Downloader")
    print("="*60)
    
    # Create models directory
    models_dir = Path(__file__).parent / "models"
    models_dir.mkdir(exist_ok=True)
    
    # Show available models
    print("\n📦 Available Models:\n")
    for i, (key, model) in enumerate(MODELS.items(), 1):
        default = " ⭐ RECOMMENDED" if key == DEFAULT_MODEL else ""
        print(f"   {i}. {model['name']}{default}")
        print(f"      Size: ~{model['size_mb']} MB")
        print(f"      {model['description']}\n")
    
    # Get user choice
    print("Choose a model (1-4) or press Enter for recommended:")
    try:
        choice = input(">>> ").strip()
        
        if not choice:
            model_key = DEFAULT_MODEL
        else:
            model_key = list(MODELS.keys())[int(choice) - 1]
    except (ValueError, IndexError):
        print("Invalid choice, using recommended model.")
        model_key = DEFAULT_MODEL
    
    model = MODELS[model_key]
    destination = models_dir / model["filename"]
    
    # Check if already downloaded
    if destination.exists():
        print(f"\n✅ Model already exists: {model['filename']}")
        print(f"   Location: {destination}")
        print("\n" + "="*60)
        print("  ✨ Ready! Run 'python run.py' to start your AI")
        print("="*60 + "\n")
        return
    
    print(f"\n🚀 Downloading: {model['name']}")
    print(f"   Size: ~{model['size_mb']} MB")
    print(f"   This may take a few minutes...\n")
    
    try:
        # Use GPT4All to download the model
        from gpt4all import GPT4All
        
        # GPT4All will download to its default location, then we'll use it from there
        print("📥 Downloading via GPT4All...")
        gpt = GPT4All(
            model_name=model["filename"],
            model_path=str(models_dir),
            allow_download=True,
        )
        
        print(f"\n✅ Model downloaded successfully!")
        print(f"   Location: {models_dir / model['filename']}")
        
        # Update config
        config_path = Path(__file__).parent / "config.py"
        if config_path.exists():
            content = config_path.read_text()
            # Update the MODEL_PATH in config
            new_model_path = f'MODEL_PATH = os.getenv("MODEL_PATH", str(MODELS_DIR / "{model["filename"]}"))'
            
        print("\n" + "="*60)
        print("  ✨ Setup Complete! Run 'python run.py' to start your AI")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        print("\nTry downloading manually:")
        print(f"1. Go to: https://gpt4all.io/models/")
        print(f"2. Download: {model['filename']}")
        print(f"3. Save to: {models_dir}")


if __name__ == "__main__":
    main()
