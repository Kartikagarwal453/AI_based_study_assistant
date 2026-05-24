# AI-Powered Study Assistant 📚

An intelligent RAG (Retrieval-Augmented Generation) based study assistant that helps students prepare efficiently for competitive exams by finding relevant study materials, generating practice questions, quizzes, and creating personalized study plans.

## ✨ Features

### 🎯 Core Features
- **Multi-Format Document Support**: Upload and process PDF, DOCX, and TXT files
- **Intelligent Q&A**: Ask questions and get detailed answers from your study materials
- **Adaptive Quiz Generation**: Create quizzes with multiple difficulty levels (Easy/Medium/Hard)
- **Multiple Question Types**: MCQ, True/False, Short Answer, Fill-in-the-Blanks
- **Flashcard Generation**: Quick revision cards for memorization
- **Study Plan Generator**: Personalized study schedules based on exam timeline
- **Spaced Repetition**: Smart revision scheduling for better retention

### 📊 Analytics & Tracking
- **Progress Dashboard**: Visual analytics with charts and graphs
- **Performance Tracking**: Monitor accuracy by topic and difficulty
- **Quiz History**: Track all your quiz attempts and scores
- **Session Export**: Save your study session data as JSON

### 🎨 Modern UI
- Beautiful gradient-based design with glassmorphism effects
- Responsive layout with intuitive navigation
- Interactive charts using Plotly
- Dark theme optimized for extended study sessions

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Google Gemini API key

### Installation

1. **Clone or download this project**

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux/Mac
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up your API key**:
   - Create a `.env` file in the project root
   - Add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

### Usage

#### Step 1: Ingest Study Materials

Run the ingestion script to process your study materials:

```bash
python ingest.py
```

**Interactive Mode Options:**
1. Ingest a single file
2. Ingest multiple files
3. Ingest all files from a directory

**Command Line Mode:**
```bash
python ingest.py path/to/file1.pdf path/to/file2.docx
```

#### Step 2: Launch the Application

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

## 📖 How to Use

### 1. Study Assistant Tab
- Enter your question about any topic from your study materials
- Get detailed explanations with examples and key points
- View source documents used to generate the answer

### 2. Generate Quiz Tab
- Select topic, question type, and difficulty level
- Choose number of questions (1-10)
- Generate quiz and record your score for tracking

### 3. Practice Questions Tab
- Generate open-ended practice questions
- Perfect for deep understanding and exam preparation

### 4. Flashcards Tab
- Create quick revision flashcards
- Ideal for memorizing key concepts and definitions

### 5. Study Planner Tab
- Set your exam date
- List topics to cover
- Get a personalized day-by-day study plan
- View topic summaries for quick revision

### 6. Progress Dashboard Tab
- View overall statistics (topics studied, quizzes taken, accuracy)
- Analyze performance by difficulty level
- Track performance by topic
- Review recent quiz attempts

## 📁 Project Structure

```
RAG-PROJECT FOR MINIP/
├── app.py                    # Main Streamlit application
├── ingest.py                 # Document ingestion script
├── config.py                 # Configuration settings
├── document_processor.py     # Multi-format document processing
├── quiz_generator.py         # Quiz and question generation
├── study_planner.py          # Study plan and spaced repetition
├── session_manager.py        # Progress tracking and analytics
├── requirements.txt          # Python dependencies
├── .env                      # API keys (create this)
├── chroma_db/               # Vector database (auto-created)
├── uploaded_docs/           # Uploaded files (auto-created)
└── session_data/            # Exported session data (auto-created)
```

## 🛠️ Technology Stack

- **Frontend**: Streamlit with custom CSS
- **LLM**: Google Gemini 2.0 Flash
- **Embeddings**: HuggingFace all-MiniLM-L6-v2
- **Vector Database**: ChromaDB
- **Framework**: LangChain
- **Visualizations**: Plotly
- **Document Processing**: PyPDF2, python-docx

## 🎓 Use Cases

Perfect for students preparing for:
- JEE (Joint Entrance Examination)
- NEET (National Eligibility cum Entrance Test)
- GATE (Graduate Aptitude Test in Engineering)
- CAT (Common Admission Test)
- UPSC (Union Public Service Commission)
- Any competitive exam or academic study

## 💡 Tips for Best Results

1. **Quality Study Materials**: Upload comprehensive, well-structured documents
2. **Specific Questions**: Ask clear, specific questions for better answers
3. **Regular Practice**: Take quizzes regularly to track improvement
4. **Use Spaced Repetition**: Follow the study plan for optimal retention
5. **Track Progress**: Review your dashboard weekly to identify weak areas

## 🔧 Configuration

Edit `config.py` to customize:
- Chunk size and overlap for document processing
- Number of retrieval results
- Difficulty levels
- Quiz parameters
- Model settings

## 📝 Session Management

- **Export Session**: Click "Export Session Data" in sidebar to save progress
- **Reset Session**: Clear all progress and start fresh
- **Session Data**: Stored in `session_data/` directory as JSON files

## 🤝 Contributing

This is a college mini project. Feel free to fork and enhance!

## 📄 License

This project is created for educational purposes.

## 🙏 Acknowledgments

- Google Gemini AI for powerful language models
- LangChain for RAG framework
- Streamlit for amazing web framework
- HuggingFace for embedding models

---

**Made with ❤️ for competitive exam aspirants**
