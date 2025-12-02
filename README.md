# 🤖 Nova - Personal AI Assistant

<div align="center">

![Personal AI Banner](https://img.shields.io/badge/Runs_Locally-No_GPU_Required-brightgreen)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-purple)
![Platform](https://img.shields.io/badge/Platform-Windows%20|%20Linux%20|%20Mac-orange)

**A fully local AI assistant that runs on your laptop without requiring a GPU or internet connection.**

*Fast, private, and customizable!*

</div>

---

## 📸 Screenshots

### Welcome Screen
![Welcome Screen](screenshots/welcome-screen.png)

### AI Chat Response
![Chat Demo](screenshots/chat-response.png)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🚀 **Fast CPU Inference** | Uses quantized models optimized for CPU |
| 💻 **No GPU Required** | Runs smoothly on regular laptops |
| 🔒 **100% Private** | All data stays on your machine |
| 📚 **Personal Knowledge Base** | "Train" the AI with your own documents |
| 🎨 **Beautiful Web UI** | Modern, responsive dark theme interface |
| ⌨️ **Terminal Mode** | Quick access via command line |
| 📄 **Document Support** | Load PDFs, Word docs, text files |
| 🌐 **Offline Ready** | Works without internet connection |

---

## 🚀 Quick Start

### Windows (Easiest)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/persona-AI.git
   cd persona-AI
   ```

2. **Run the setup script:**
   ```batch
   setup.bat
   ```
   This will:
   - Create a virtual environment
   - Install all dependencies
   - Download the AI model (~1.9 GB)

3. **Start your AI:**
   ```batch
   start.bat
   ```

4. **Open in browser:**
   ```
   http://127.0.0.1:8000
   ```

### Manual Installation (All Platforms)

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download a model:**
   ```bash
   python download_model.py
   ```

4. **Start the AI:**
   ```bash
   python run.py
   ```

---

## 🎯 Usage

### Web Interface
Open `http://127.0.0.1:8000` in your browser for the full chat experience with:
- ⚡ Streaming responses (see text appear in real-time)
- 💬 Conversation history
- 📚 Knowledge base management
- 🌙 Beautiful dark theme UI

### Terminal Mode
For quick interactions without the web server:
```bash
python chat.py
```

**Commands:**
| Command | Description |
|---------|-------------|
| `/quit` | Exit the chat |
| `/clear` | Clear conversation history |
| `/add <text>` | Add text to knowledge base |
| `/help` | Show help message |

---

## 📚 Knowledge Base

The knowledge base lets you "teach" Nova about your specific context without retraining the model. It uses semantic search to find relevant information and inject it into responses.

### Adding Knowledge

**Via Web UI:**
1. Click "Knowledge Base" in the sidebar
2. Enter your text or upload files
3. Click "Add to Knowledge Base"

**Via Terminal:**
```bash
python chat.py
> /add My company uses Python 3.11 and FastAPI for all backend services.
```

**Via API:**
```bash
curl -X POST http://127.0.0.1:8000/api/knowledge \
  -H "Content-Type: application/json" \
  -d '{"content": "Your knowledge text here"}'
```

### Supported File Types
- `.txt` - Plain text files
- `.md` - Markdown files
- `.pdf` - PDF documents
- `.docx` - Word documents
- `.py`, `.js`, `.json` - Code files

---

## ⚙️ Configuration

Edit `config.py` to customize your AI:

```python
# AI Personality
AI_NAME = "Nova"                    # Change the AI's name
AI_PERSONALITY = "helpful, friendly assistant"

# Performance Settings
CONTEXT_LENGTH = 2048              # Max context window
MAX_TOKENS = 512                   # Max response length
N_THREADS = 4                      # CPU threads (adjust for your PC)

# Server Settings
HOST = "127.0.0.1"
PORT = 8000
```

---

## 🤔 Available Models

Run `python download_model.py` to choose a model:

| Model | Size | RAM | Speed | Quality |
|-------|------|-----|-------|---------|
| **Orca Mini 3B** ⭐ | 1.9 GB | ~2 GB | ⚡⚡⚡ | Good |
| Phi-2 2.7B | 1.6 GB | ~2 GB | ⚡⚡⚡ | Good |
| Mistral 7B | 4.1 GB | ~5 GB | ⚡⚡ | Best |
| GPT4All Falcon | 4.0 GB | ~5 GB | ⚡⚡ | Better |

---

## 🛠️ API Reference

### Chat Endpoint
```bash
POST /api/chat
{
    "message": "Hello!",
    "history": [],
    "temperature": 0.7,
    "stream": true
}
```

### Knowledge Base
```bash
# List all entries
GET /api/knowledge

# Add new entry
POST /api/knowledge
{"content": "text", "metadata": {}}

# Delete entry
DELETE /api/knowledge/{id}

# Search
POST /api/knowledge/search
{"query": "search term", "top_k": 5}
```

### Status
```bash
GET /api/status
```

---

## 📁 Project Structure

```
persona-AI/
├── 🚀 run.py              # Main startup script
├── ⌨️ chat.py             # Terminal chat interface
├── 📥 download_model.py   # Model downloader
├── ⚙️ config.py           # Configuration settings
├── 🧠 ai_engine.py        # Core AI inference engine
├── 📚 knowledge_base.py   # Knowledge storage & search
├── 🌐 server.py           # FastAPI web server
├── 📦 requirements.txt    # Python dependencies
├── 📜 setup.bat           # Windows setup script
├── ▶️ start.bat           # Windows start script
├── 📂 frontend/
│   └── index.html         # Web chat interface
├── 📂 models/             # Downloaded AI models (gitignored)
├── 📂 data/               # Knowledge base storage (gitignored)
└── 📂 screenshots/        # README images
```

---

## 🔧 Troubleshooting

### "Model not found"
Run `python download_model.py` to download a model.

### Slow responses
1. Use `Orca Mini 3B` (smallest and fastest model)
2. Reduce `MAX_TOKENS` in `config.py`
3. Increase `N_THREADS` if you have more CPU cores

### Installation errors on Windows
Make sure you have Python 3.10+ installed from [python.org](https://python.org)

### Out of memory
Use a smaller model (Orca Mini or Phi-2)

---

## 💡 Tips for Best Experience

1. **Personalize Nova:** Add your frequently needed information to the knowledge base
2. **Adjust creativity:** Higher temperature (0.8-1.0) = more creative; Lower (0.3-0.5) = more focused
3. **Context matters:** Include relevant context in your questions for better answers
4. **Use terminal mode:** For quick questions when you don't need the full UI

---

## 🙏 Credits

- [GPT4All](https://gpt4all.io/) - Local AI inference engine
- [Orca Mini](https://huggingface.co/pankajmathur/orca_mini_3b) - Efficient language model
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework

---

## 📄 License

MIT License - Feel free to use and modify!

---

<div align="center">

**Made with ❤️ for everyone who wants AI that respects their privacy**

⭐ Star this repo if you find it useful!

</div>
