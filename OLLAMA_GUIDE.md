# Ollama Integration - Quick Start Guide

## What Changed

Your AI Study Assistant now supports **Ollama** for running local LLMs! This means you can use the app completely offline without needing a Google Gemini API key.

## Current Configuration

✅ **Ollama is now the default LLM**
- Model: `llama3.2` (configurable in `config.py`)
- Base URL: `http://localhost:11434`
- Temperature: `0.3`

## Prerequisites

### 1. Install Ollama

Download and install Ollama from: https://ollama.com/download

### 2. Pull a Model

After installing Ollama, pull a model:

```bash
# Recommended for study assistant (fast and capable)
ollama pull llama3.2

# Other good options:
ollama pull llama2        # Older but stable
ollama pull mistral       # Fast and efficient
ollama pull phi           # Lightweight
ollama pull codellama     # Good for technical content
```

### 3. Verify Ollama is Running

```bash
ollama list  # Should show your installed models
```

## Running the App

### With Ollama (Default)

```bash
streamlit run app.py
```

That's it! No API key needed.

### Switch Back to Gemini

If you want to use Google Gemini instead:

1. Edit `config.py`:
   ```python
   USE_OLLAMA = False  # Change True to False
   ```

2. Make sure your `.env` file has:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Configuration Options

Edit `config.py` to customize:

```python
# Ollama Configuration
USE_OLLAMA = True  # Set to False to use Gemini
OLLAMA_MODEL = "llama3.2"  # Change to any installed Ollama model
OLLAMA_BASE_URL = "http://localhost:11434"  # Default Ollama URL
LLM_TEMPERATURE = 0.3  # Creativity level (0.0-1.0)
```

## Available Ollama Models

| Model | Size | Best For | Speed |
|-------|------|----------|-------|
| llama3.2 | ~2GB | General purpose, good balance | Fast |
| llama2 | ~4GB | Stable, well-tested | Medium |
| mistral | ~4GB | Efficient, good reasoning | Fast |
| phi | ~1.5GB | Lightweight, quick responses | Very Fast |
| codellama | ~4GB | Technical/programming content | Medium |

## Troubleshooting

### "Connection refused" error

**Problem**: Ollama service not running

**Solution**:
```bash
# Start Ollama (it should auto-start after installation)
ollama serve
```

### "Model not found" error

**Problem**: Model not pulled

**Solution**:
```bash
ollama pull llama3.2
```

### Slow responses

**Problem**: Model too large for your hardware

**Solution**: Try a smaller model like `phi`:
```bash
ollama pull phi
```

Then update `config.py`:
```python
OLLAMA_MODEL = "phi"
```

## Performance Comparison

### Ollama (Local)
- ✅ **Pros**: Free, private, offline, no API limits
- ⚠️ **Cons**: Requires good hardware, slower than cloud APIs

### Google Gemini (Cloud)
- ✅ **Pros**: Very fast, powerful, no local resources needed
- ⚠️ **Cons**: Requires API key, internet connection, usage limits

## Current App Status

The app is now running a **simplified version** to ensure Ollama works correctly.

**Features Available**:
- ✅ Question answering with RAG
- ✅ Context retrieval from study materials
- ✅ Ollama/Gemini switching

**Full UI Features** (will be restored after confirming Ollama works):
- Quiz generation
- Flashcards
- Study planner
- Progress dashboard

## Next Steps

1. **Test the app**: Ask a question about your study materials
2. **Verify Ollama works**: Check if responses are generated
3. **Once confirmed**: I'll restore the full UI with all features

## Need Help?

Common commands:
```bash
# Check Ollama status
ollama list

# Test Ollama directly
ollama run llama3.2 "What is a linked list?"

# View Ollama logs
ollama logs

# Restart Ollama
# On Windows: Restart the Ollama service from Task Manager
# On Mac/Linux: killall ollama && ollama serve
```

---

**Made with ❤️ for competitive exam aspirants | Now with Local LLM Support!**
