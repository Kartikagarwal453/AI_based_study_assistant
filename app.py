"""
AI-Powered Study Assistant - Complete Application with Document Filtering
Created fresh to avoid syntax errors
"""
import streamlit as st
import os
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

# LangChain imports
from langchain_community.llms import Ollama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Plotly for visualizations
import plotly.graph_objects as go
import plotly.express as px

# Import custom modules
import config
from document_processor import DocumentProcessor, validate_file
from quiz_generator import QuizGenerator
from study_planner import StudyPlanner
from session_manager import SessionManager

load_dotenv()

# Check API key (only needed for Gemini)
if not config.USE_OLLAMA and "GOOGLE_API_KEY" not in os.environ:
    st.error("GOOGLE_API_KEY not set. Please set it in your .env file.")
    st.stop()

@st.cache_resource
def load_components():
    """Load LLM, retriever, and embeddings"""
    print("Loading components...")
    
    embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
    
    if not config.DB_DIR.exists():
        return None, None, None
    
    vectorstore = Chroma(
        persist_directory=str(config.DB_DIR),
        embedding_function=embeddings
    )
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": config.TOP_K_RESULTS})
    
    # Initialize LLM based on configuration
    if config.USE_OLLAMA:
        print(f"Using Ollama with model: {config.OLLAMA_MODEL}")
        llm = Ollama(
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL,
            temperature=config.LLM_TEMPERATURE
        )
    else:
        print(f"Using Google Gemini with model: {config.LLM_MODEL}")
        llm = ChatGoogleGenerativeAI(
            model=config.LLM_MODEL,
            temperature=config.LLM_TEMPERATURE
        )
    
    print("Components loaded successfully!")
    return llm, retriever, embeddings

# Load components
llm, retriever, embeddings = load_components()

# Initialize session manager
session_mgr = SessionManager()

# Page configuration
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon="📚",
    layout=config.APP_LAYOUT,
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 5px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        padding: 10px 20px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .stTextInput > div > div > input {
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
        border: 2px solid transparent;
        transition: all 0.3s ease;
        color: #000;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #000;
        opacity: 1;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        border: none;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
        color: #000;
    }
    
    .stFileUploader > div {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        border: 2px dashed rgba(255, 255, 255, 0.3);
        padding: 2rem;
    }
    
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    .stSuccess, .stInfo {
        background-color: rgba(255, 255, 255, 0.95);
        border-radius: 10px;
        padding: 1rem;
    }
    
    h1, h2, h3 {
        color: white;
        font-weight: 700;
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Make the selectbox text black */
    [data-testid="stSidebar"] .stSelectbox div {
        color: #000 !important;
    }
            
    input, textarea, div[contenteditable="true"] {
        caret-color: #000 !important;
    }



</style>
""", unsafe_allow_html=True)

if llm is None or retriever is None:
    st.error(f"Vector database not found at {config.DB_DIR}. Please run ingest.py first!")
    st.info("Run: python ingest.py to create the database")
    st.stop()

# Initialize generators
quiz_gen = QuizGenerator(llm, retriever)
study_planner = StudyPlanner(llm, retriever)

# Helper functions
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def get_available_documents():
    """Get list of unique source documents in the database"""
    try:
        vectorstore = Chroma(
            persist_directory=str(config.DB_DIR),
            embedding_function=embeddings
        )
        collection = vectorstore._collection
        results = collection.get(include=['metadatas'])
        
        if results and 'metadatas' in results:
            sources = set()
            for metadata in results['metadatas']:
                # Check both 'source_file' (new) and 'source' (old) fields
                source = metadata.get('source_file') or metadata.get('source', 'Unknown')
                if source != 'Unknown':
                    # Extract just the filename if it's a full path
                    source = Path(source).name
                    sources.add(source)
            return sorted(list(sources))
        return []
    except Exception as e:
        print(f"Error getting documents: {e}")
        return []

def get_filtered_retriever(source_filter=None):
    """Get retriever with optional source file filter"""
    vectorstore = Chroma(
        persist_directory=str(config.DB_DIR),
        embedding_function=embeddings
    )
    
    if source_filter and source_filter != "All Documents":
        # Try filtering by both source_file and source fields
        # Note: ChromaDB doesn't support $regex, so we use exact match
        return vectorstore.as_retriever(
            search_kwargs={
                "k": config.TOP_K_RESULTS,
                "filter": {
                    "$or": [
                        {"source_file": source_filter},
                        {"source": source_filter}
                    ]
                }
            }
        )
    else:
        return vectorstore.as_retriever(search_kwargs={"k": config.TOP_K_RESULTS})

def list_documents_with_counts():
    """List all documents in the database with chunk counts"""
    try:
        vectorstore = Chroma(
            persist_directory=str(config.DB_DIR),
            embedding_function=embeddings
        )
        results = vectorstore.get()
        sources = {}
        
        # Count chunks per document
        for metadata in results['metadatas']:
            source = metadata.get('source_file') or metadata.get('source', 'Unknown')
            source_name = Path(source).name if source != 'Unknown' else source
            sources[source_name] = sources.get(source_name, 0) + 1
        
        return sorted(sources.items())
    except Exception as e:
        print(f"Error listing documents: {e}")
        return []

def delete_document_from_db(document_name):
    """Delete a specific document from the database"""
    try:
        vectorstore = Chroma(
            persist_directory=str(config.DB_DIR),
            embedding_function=embeddings
        )
        
        # Get all documents
        results = vectorstore.get()
        
        # Find IDs to delete
        ids_to_delete = []
        for i, metadata in enumerate(results['metadatas']):
            source = metadata.get('source_file') or metadata.get('source', 'Unknown')
            source_name = Path(source).name if source != 'Unknown' else source
            
            if source_name == document_name:
                ids_to_delete.append(results['ids'][i])
        
        if ids_to_delete:
            vectorstore.delete(ids=ids_to_delete)
            return True, f"Successfully deleted {len(ids_to_delete)} chunks from '{document_name}'"
        else:
            return False, f"Document '{document_name}' not found in database"
    except Exception as e:
        return False, f"Error deleting document: {str(e)}"

# Sidebar
with st.sidebar:
    st.title("Navigation")
    
    st.markdown("---")
    
    # Quick stats
    stats = session_mgr.get_study_statistics()
    st.metric("Topics Studied", len(stats["topics_studied"]))
    st.metric("Quizzes Taken", stats["total_quizzes"])
    st.metric("Accuracy", f"{stats.get('accuracy', 0):.1f}%")
    
    st.markdown("---")
    
    # Document Filter - THE KEY FEATURE!
    st.subheader("Document Filter")
    available_docs = get_available_documents()
    
    if available_docs:
        doc_options = ["All Documents"] + available_docs
        selected_doc = st.selectbox(
            "Query from:",
            doc_options,
            key="selected_document",
            help="Select a specific document to query, or 'All Documents' to search across all files"
        )
        
        if selected_doc != "All Documents":
            st.success(f"Active Filter: {selected_doc}")
            st.info("Answers will only come from this document")
    else:
        selected_doc = "All Documents"
        st.info("No documents found in database")
    
    st.markdown("---")
    
    # Manage Documents Section
    st.subheader("📚 Manage Documents")
    
    # Initialize session state for delete confirmation
    if 'delete_confirm' not in st.session_state:
        st.session_state.delete_confirm = None
    
    docs_with_counts = list_documents_with_counts()
    
    if docs_with_counts:
        st.markdown(f"<div style='color: rgba(255,255,255,0.8); margin-bottom: 10px;'>Total: {len(docs_with_counts)} document(s)</div>", unsafe_allow_html=True)
        
        for doc_name, chunk_count in docs_with_counts:
            # Show confirm/cancel buttons if this document is pending deletion
            if st.session_state.delete_confirm == doc_name:
                st.markdown(f"""
                <div style='background: rgba(255,107,107,0.2); padding: 12px; border-radius: 8px; border-left: 4px solid #ff6b6b; margin-bottom: 10px;'>
                    <div style='color: white; font-weight: 600; margin-bottom: 4px;'>⚠️ Delete "{doc_name}"?</div>
                    <div style='color: rgba(255,255,255,0.7); font-size: 0.85em;'>{chunk_count} chunks will be removed</div>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✓ Confirm Delete", key=f"confirm_{doc_name}", type="primary", use_container_width=True):
                        success, message = delete_document_from_db(doc_name)
                        if success:
                            st.success(message)
                            st.session_state.delete_confirm = None
                            st.rerun()
                        else:
                            st.error(message)
                            st.session_state.delete_confirm = None
                with col2:
                    if st.button("✗ Cancel", key=f"cancel_{doc_name}", use_container_width=True):
                        st.session_state.delete_confirm = None
                        st.rerun()
            else:
                # Normal document display with delete button
                st.markdown(f"""
                <div style='background: rgba(255,255,255,0.1); padding: 10px 12px; border-radius: 8px; margin-bottom: 8px; border-left: 3px solid #667eea;'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <div>
                            <div style='color: white; font-weight: 500; margin-bottom: 2px;'>📄 {doc_name}</div>
                            <div style='color: rgba(255,255,255,0.6); font-size: 0.8em;'>{chunk_count} chunks</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("🗑️ Delete", key=f"delete_{doc_name}", help=f"Delete {doc_name}", use_container_width=True):
                    st.session_state.delete_confirm = doc_name
                    st.rerun()
    else:
        st.info("📭 No documents in database yet")
    
    st.markdown("---")
    
    # Document upload
    st.subheader("Upload Study Material")
    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX, or TXT files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="Upload your study materials to add them to the knowledge base"
    )
    
    if uploaded_files:
        if st.button("Process Uploaded Files"):
            with st.spinner("Processing files..."):
                processor = DocumentProcessor()
                all_chunks = []
                
                for uploaded_file in uploaded_files:
                    file_path = config.UPLOAD_DIR / uploaded_file.name
                    
                    # Save file
                    try:
                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        st.info(f"Saved {uploaded_file.name} to {file_path}")
                    except Exception as e:
                        st.error(f"Error saving {uploaded_file.name}: {str(e)}")
                        continue
                    
                    # Process file
                    try:
                        st.info(f"Processing {uploaded_file.name}...")
                        metadata = {"source_file": uploaded_file.name}
                        chunks = processor.process_file(str(file_path), metadata)
                        
                        if chunks:
                            all_chunks.extend(chunks)
                            st.success(f"✓ Processed {uploaded_file.name} - {len(chunks)} chunks created")
                        else:
                            st.warning(f"⚠ {uploaded_file.name} produced 0 chunks - file may be empty or unreadable")
                            
                    except Exception as e:
                        st.error(f"✗ Error processing {uploaded_file.name}: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
                
                st.info(f"📊 Total chunks collected: {len(all_chunks)}")
                
                if all_chunks:
                    try:
                        vectorstore = Chroma(
                            persist_directory=str(config.DB_DIR),
                            embedding_function=embeddings
                        )
                        vectorstore.add_documents(all_chunks)
                        st.success(f"🎉 Added {len(all_chunks)} chunks to knowledge base!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error adding to database: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
                else:
                    st.warning("⚠ No chunks were created. Please check:")
                    st.markdown("""
                    - File format is PDF, DOCX, or TXT
                    - File is not empty
                    - File is not corrupted
                    - File contains readable text
                    """)
    
    st.markdown("---")
    
    # Session management
    if st.button("Export Session Data"):
        filepath = session_mgr.export_session_data()
        st.success(f"Exported to: {Path(filepath).name}")
    
    if st.button("Reset Session"):
        session_mgr.reset_session()
        st.success("Session reset!")
        st.rerun()

# Main content
st.title("AI Study Assistant")
st.markdown("### Your RAG-powered companion for competitive exam preparation")

# Create tabs
tabs = st.tabs([
    "Study Assistant",
    "Generate Quiz",
    "Practice Questions",
    "Flashcards",
    "Study Planner",
    "Progress Dashboard"
])

# Tab 1: Study Assistant (WITH DOCUMENT FILTERING!)
with tabs[0]:
    st.header("Find Relevant Study Material")
    st.markdown("Ask questions and get detailed explanations from your study materials.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        study_input = st.text_input(
            "Enter your question:",
            placeholder="e.g., Explain the concept of linked lists",
            key="study_input"
        )
    with col2:
        st.write("")
        st.write("")
        study_btn = st.button("Get Answer", key="study_btn", use_container_width=True)
    
    if study_btn and study_input:
        session_mgr.add_topic_studied(study_input)
        
        with st.spinner("Thinking..."):
            study_prompt = ChatPromptTemplate.from_template(
                """You are an expert study assistant for competitive exams. Use the following context to provide a comprehensive answer.

Context:
{context}

Question:
{question}

Provide a detailed, well-structured answer with:
1. Clear explanation of concepts
2. Examples where applicable
3. Key points to remember
4. Common mistakes to avoid (if relevant)

Answer:"""
            )
            
            # USE FILTERED RETRIEVER HERE!
            study_chain = (
                {"context": get_filtered_retriever(selected_doc) | format_docs, "question": RunnablePassthrough()}
                | study_prompt
                | llm
                | StrOutputParser()
            )
            
            response = study_chain.invoke(study_input)

            # Get retrieved documents for confidence evaluation
            docs = get_filtered_retriever(selected_doc).invoke(study_input)
            context = format_docs(docs)
            
            st.markdown("### Answer:")
            st.markdown(response)

            # Evaluate confidence
            with st.spinner("Evaluating answer confidence..."):
                confidence_prompt = ChatPromptTemplate.from_template(
                    """Based on the context provided and the answer generated, rate the confidence/accuracy of this answer on a scale of 0-100.

Context quality factors to consider:
- Does the context contain relevant information for the question?
- Is the context complete enough to answer the question fully?
- Does the answer align well with the context provided?
- Is there sufficient evidence in the context to support the answer?

Context:
{context}

Question:
{question}

Answer:
{answer}

Provide ONLY a number between 0-100 representing the confidence percentage. No explanation, just the number."""
                )
                
                try:
                    confidence_response = llm.invoke(
                        confidence_prompt.format(
                            context=context,
                            question=study_input,
                            answer=response
                        )
                    )
                    
                    # Extract number from response
                    import re
                    confidence_match = re.search(r'\d+', str(confidence_response))
                    if confidence_match:
                        confidence_score = int(confidence_match.group())
                        confidence_score = max(0, min(100, confidence_score))  # Clamp to 0-100
                    else:
                        confidence_score = 50  # Default if parsing fails
                    
                    # Determine confidence level and color
                    if confidence_score >= 80:
                        confidence_level = "High Confidence"
                        confidence_color = "#10b981"  # Green
                        confidence_icon = "🟢"
                        confidence_msg = [
                            "✓ Retrieved context is highly relevant",
                            "✓ Answer fully supported by source material",
                            "✓ Clear and complete response"
                        ]
                    elif confidence_score >= 60:
                        confidence_level = "Medium Confidence"
                        confidence_color = "#f59e0b"  # Yellow/Orange
                        confidence_icon = "🟡"
                        confidence_msg = [
                            "⚠ Context partially covers the question",
                            "⚠ Answer may need verification",
                            "💡 Check source documents for completeness"
                        ]
                    else:
                        confidence_level = "Low Confidence"
                        confidence_color = "#ef4444"  # Red
                        confidence_icon = "🔴"
                        confidence_msg = [
                            "⚠ Limited relevant context found",
                            "⚠ Answer may be incomplete or uncertain",
                            "💡 Strongly recommend verifying with source documents"
                        ]
                    
                    # Display confidence badge
                    st.markdown("---")
                    st.markdown(f"""
                    <div style='background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%); 
                                padding: 20px; border-radius: 10px; border-left: 4px solid {confidence_color}; margin: 20px 0;'>
                        <div style='font-size: 1.1em; font-weight: 600; color: {confidence_color}; margin-bottom: 10px;'>
                            📊 Answer Confidence: {confidence_score}% {confidence_icon} {confidence_level}
                        </div>
                        <div style='margin-top: 10px; color: rgba(255,255,255,0.9);'>
                            {'<br>'.join(confidence_msg)}
                        </div>
                        <div style='margin-top: 15px; padding-top: 15px; border-top: 1px solid rgba(255,255,255,0.2); 
                                    font-size: 0.9em; color: rgba(255,255,255,0.7);'>
                            💡 Tip: Expand "View Source Documents" below to verify the answer against retrieved content
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Progress bar
                    st.progress(confidence_score / 100)
                    
                except Exception as e:
                    st.warning(f"Could not evaluate confidence: {str(e)}")

            
            # Show source documents
            with st.expander("View Source Documents"):
                docs = get_filtered_retriever(selected_doc).invoke(study_input)
                for i, doc in enumerate(docs, 1):
                    source = doc.metadata.get('source_file', 'Unknown')
                    st.markdown(f"**Source {i}: {source}**")
                    st.text(doc.page_content[:300] + "...")
                    st.markdown("---")

# Tab 2: Generate Quiz
with tabs[1]:
    st.header("Generate Quiz")
    st.markdown("Test your knowledge with AI-generated quizzes!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        quiz_topic = st.text_input(
            "Topic:",
            placeholder="e.g., Data Structures",
            key="quiz_topic"
        )
    
    with col2:
        quiz_type = st.selectbox(
            "Question Type:",
            list(config.QUESTION_TYPES.keys()),
            format_func=lambda x: config.QUESTION_TYPES[x],
            key="quiz_type"
        )
    
    with col3:
        quiz_difficulty = st.selectbox(
            "Difficulty:",
            config.DIFFICULTY_LEVELS,
            index=1,
            key="quiz_difficulty"
        )
    
    col4, col5 = st.columns([1, 3])
    with col4:
        num_questions = st.number_input(
            "Number of Questions:",
            min_value=1,
            max_value=10,
            value=1,
            key="num_questions"
        )
    
    if st.button("Generate Quiz", key="gen_quiz_btn"):
        if quiz_topic:
            session_mgr.add_topic_studied(quiz_topic)
            
            with st.spinner("Creating your quiz..."):
                if quiz_type == "MCQ":
                    result = quiz_gen.generate_mcq(quiz_topic, quiz_difficulty, num_questions)
                elif quiz_type == "TRUE_FALSE":
                    result = quiz_gen.generate_true_false(quiz_topic, num_questions)
                elif quiz_type == "SHORT_ANSWER":
                    result = quiz_gen.generate_short_answer(quiz_topic, quiz_difficulty, num_questions)
                elif quiz_type == "FILL_BLANK":
                    result = quiz_gen.generate_fill_blanks(quiz_topic, num_questions)
                
                st.markdown("### Your Quiz:")
                st.markdown(result)
                
                st.markdown("---")
                st.markdown("#### Record Your Score")
                col_score1, col_score2, col_score3 = st.columns(3)
                with col_score1:
                    score = st.number_input("Your Score:", min_value=0, max_value=num_questions, value=0, key="quiz_score")
                with col_score2:
                    st.write("")
                    st.write("")
                    if st.button("Save Score"):
                        session_mgr.record_quiz_attempt(
                            quiz_topic, quiz_difficulty, score, num_questions, config.QUESTION_TYPES[quiz_type]
                        )
                        st.success("Score saved!")
        else:
            st.warning("Please enter a topic!")

# Tab 3: Practice Questions
with tabs[2]:
    st.header("Practice Questions")
    st.markdown("Generate open-ended practice questions for deep understanding.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        practice_topic = st.text_input(
            "Topic:",
            placeholder="e.g., Algorithms",
            key="practice_topic"
        )
    with col2:
        practice_difficulty = st.selectbox(
            "Difficulty:",
            config.DIFFICULTY_LEVELS,
            index=1,
            key="practice_difficulty"
        )
    
    if st.button("Generate Questions", key="gen_practice_btn"):
        if practice_topic:
            session_mgr.add_topic_studied(practice_topic)
            
            with st.spinner("Generating practice questions..."):
                result = quiz_gen.generate_practice_questions(practice_topic, practice_difficulty)
                
                st.markdown("### Practice Questions:")
                st.markdown(result)
        else:
            st.warning("Please enter a topic!")

# Tab 4: Flashcards
with tabs[3]:
    st.header("Flashcards")
    st.markdown("Create flashcards for quick revision and memorization.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        flashcard_topic = st.text_input(
            "Topic:",
            placeholder="e.g., Important Formulas",
            key="flashcard_topic"
        )
    with col2:
        num_cards = st.number_input(
            "Number of Cards:",
            min_value=5,
            max_value=20,
            value=10,
            key="num_cards"
        )
    
    if st.button("Generate Flashcards", key="gen_flashcard_btn"):
        if flashcard_topic:
            session_mgr.add_topic_studied(flashcard_topic)
            
            with st.spinner("Creating flashcards..."):
                result = quiz_gen.generate_flashcards(flashcard_topic, num_cards)
                
                st.markdown("### Your Flashcards:")
                st.markdown(result)
        else:
            st.warning("Please enter a topic!")

# Tab 5: Study Planner
with tabs[4]:
    st.header("Study Planner")
    st.markdown("Create a personalized study plan for your exam preparation.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        exam_date = st.date_input(
            "Exam Date:",
            min_value=datetime.now().date(),
            value=datetime.now().date() + timedelta(days=30),
            key="exam_date"
        )
    
    with col2:
        st.write("")
    
    topics_input = st.text_area(
        "Topics to Cover (one per line):",
        placeholder="Data Structures\nAlgorithms\nDatabase Management\nOperating Systems",
        height=150,
        key="topics_input"
    )
    
    if st.button("Generate Study Plan", key="gen_plan_btn"):
        if topics_input:
            topics = [t.strip() for t in topics_input.split("\n") if t.strip()]
            
            with st.spinner("Creating your personalized study plan..."):
                plan = study_planner.generate_study_plan(
                    exam_date.strftime("%Y-%m-%d"),
                    topics
                )
                
                st.markdown("### Your Study Plan:")
                st.markdown(plan)
                
                st.markdown("---")
                st.markdown("### Topic Summaries")
                
                for topic in topics[:3]:
                    with st.expander(f"{topic}"):
                        summary = study_planner.generate_topic_summary(topic)
                        st.markdown(summary)
        else:
            st.warning("Please enter topics to cover!")

# Tab 6: Progress Dashboard
with tabs[5]:
    st.header("Progress Dashboard")
    st.markdown("Track your learning progress and performance analytics.")
    
    stats = session_mgr.get_study_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Topics Studied",
            len(stats["topics_studied"]),
            help="Number of unique topics you've studied"
        )
    
    with col2:
        st.metric(
            "Total Quizzes",
            stats["total_quizzes"],
            help="Total number of quizzes attempted"
        )
    
    with col3:
        st.metric(
            "Questions Answered",
            stats["total_questions_answered"],
            help="Total questions you've answered"
        )
    
    with col4:
        accuracy = stats.get("accuracy", 0)
        st.metric(
            "Overall Accuracy",
            f"{accuracy:.1f}%",
            help="Your overall accuracy across all quizzes"
        )
    
    st.markdown("---")
    
    st.subheader("Performance by Difficulty")
    perf_by_diff = session_mgr.get_performance_by_difficulty()
    
    if any(perf_by_diff[level]["total"] > 0 for level in config.DIFFICULTY_LEVELS):
        diff_data = {
            "Difficulty": [],
            "Accuracy": [],
            "Questions": []
        }
        
        for level in config.DIFFICULTY_LEVELS:
            if perf_by_diff[level]["total"] > 0:
                diff_data["Difficulty"].append(level)
                diff_data["Accuracy"].append(perf_by_diff[level]["accuracy"])
                diff_data["Questions"].append(perf_by_diff[level]["total"])
        
        fig = go.Figure(data=[
            go.Bar(
                x=diff_data["Difficulty"],
                y=diff_data["Accuracy"],
                text=[f"{acc:.1f}%" for acc in diff_data["Accuracy"]],
                textposition='auto',
                marker=dict(
                    color=diff_data["Accuracy"],
                    colorscale='Viridis',
                    showscale=True
                )
            )
        ])
        
        fig.update_layout(
            title="Accuracy by Difficulty Level",
            xaxis_title="Difficulty",
            yaxis_title="Accuracy (%)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No quiz data yet. Take some quizzes to see your performance!")
    
    st.markdown("---")
    
    st.subheader("Performance by Topic")
    perf_by_topic = session_mgr.get_performance_by_topic()
    
    if perf_by_topic:
        topic_data = {
            "Topic": list(perf_by_topic.keys()),
            "Accuracy": [perf_by_topic[t]["accuracy"] for t in perf_by_topic],
            "Attempts": [perf_by_topic[t]["attempts"] for t in perf_by_topic]
        }
        
        fig2 = px.bar(
            topic_data,
            x="Topic",
            y="Accuracy",
            color="Accuracy",
            text="Accuracy",
            color_continuous_scale="Blues",
            title="Accuracy by Topic"
        )
        
        fig2.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig2.update_layout(height=400)
        
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No topic-specific data yet. Take quizzes to see your performance by topic!")
    
    st.markdown("---")
    
    st.subheader("Recent Quiz Attempts")
    recent_quizzes = session_mgr.get_recent_quizzes(5)
    
    if recent_quizzes:
        for i, quiz in enumerate(recent_quizzes, 1):
            with st.expander(f"Quiz {i}: {quiz['topic']} ({quiz['difficulty']})"):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.write(f"**Score:** {quiz['score']}/{quiz['total']}")
                with col2:
                    st.write(f"**Percentage:** {quiz['percentage']:.1f}%")
                with col3:
                    st.write(f"**Type:** {quiz['quiz_type']}")
                with col4:
                    timestamp = datetime.fromisoformat(quiz['timestamp'])
                    st.write(f"**Date:** {timestamp.strftime('%Y-%m-%d %H:%M')}")
    else:
        st.info("No quiz attempts yet. Start taking quizzes to track your progress!")

    st.markdown("---")

    # 📊 Evaluate RAG Accuracy
    with st.expander("📊 Evaluate RAG Accuracy"):
        st.markdown("Provide test questions and ground-truth answers to evaluate your RAG system.")

        test_qs = st.text_area(
            "Enter test questions (one per line):",
            height=150,
            key="rag_test_questions"
        )

        test_ans = st.text_area(
            "Enter ground truth answers (one per line):",
            height=150,
            key="rag_test_answers"
        )

        if st.button("Run RAG Evaluation", key="rag_eval_button"):
            from rag_evaluator import evaluate_rag

            questions = [q.strip() for q in test_qs.split("\n") if q.strip()]
            truths = [a.strip() for a in test_ans.split("\n") if a.strip()]

            if len(questions) != len(truths):
                st.error("❌ Number of questions and ground truth answers must be equal.")
            else:
                with st.spinner("Evaluating RAG accuracy..."):
                    try:
                        scores = evaluate_rag(llm, retriever, questions, truths)
                        st.success("✅ Evaluation complete!")
                        st.json(scores)
                    except Exception as e:
                        st.error(f"Error during evaluation: {str(e)}")

    
    if stats["topics_studied"]:
        st.markdown("---")
        st.subheader("Topics You've Studied")
        topics_cols = st.columns(3)
        for i, topic in enumerate(stats["topics_studied"]):
            with topics_cols[i % 3]:
                st.markdown(f"✓ {topic}")
