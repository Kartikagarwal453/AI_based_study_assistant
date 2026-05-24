"""
Configuration settings for the AI Study Assistant
"""
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent
DB_DIR = BASE_DIR / "chroma_db"
UPLOAD_DIR = BASE_DIR / "uploaded_docs"
SESSION_DATA_DIR = BASE_DIR / "session_data"

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
SESSION_DATA_DIR.mkdir(exist_ok=True)

# Model Configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Ollama Configuration
USE_OLLAMA = True  # Set to False to use Gemini (faster), True for Ollama (local)
OLLAMA_MODEL = "llama3.2"
OLLAMA_BASE_URL = "http://localhost:11434"  # Default Ollama URL
LLM_TEMPERATURE = 0.3

# Legacy Gemini Configuration (if USE_OLLAMA = False)
LLM_MODEL = "gemini-2.0-flash-exp"

# RAG Configuration
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K_RESULTS = 7  # Number of relevant chunks to retrieve (increased for better accuracy with multiple documents)

# Difficulty Levels
DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard"]

# Question Types
QUESTION_TYPES = {
    "MCQ": "Multiple Choice Questions",
    "TRUE_FALSE": "True/False Questions",
    "SHORT_ANSWER": "Short Answer Questions",
    "FILL_BLANK": "Fill in the Blanks"
}

# Quiz Configuration
DEFAULT_QUIZ_SIZE = 5
MCQ_OPTIONS_COUNT = 4

# Study Plan Configuration
TOPICS_PER_DAY = 3
REVISION_FREQUENCY_DAYS = 7  # Spaced repetition interval

# Supported File Formats
SUPPORTED_FORMATS = [".txt", ".pdf", ".docx"]

# UI Configuration
APP_TITLE = "AI-Powered Study Assistant 📚"
APP_LAYOUT = "wide"
THEME_PRIMARY_COLOR = "#6366f1"  # Indigo

# Exam Types (for future expansion)
EXAM_TYPES = {
    "JEE": "Joint Entrance Examination",
    "NEET": "National Eligibility cum Entrance Test",
    "GATE": "Graduate Aptitude Test in Engineering",
    "CAT": "Common Admission Test",
    "UPSC": "Union Public Service Commission",
    "GENERAL": "General Competitive Exam"
}
