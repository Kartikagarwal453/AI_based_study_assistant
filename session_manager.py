"""
Session management for tracking user progress and study statistics
"""
import streamlit as st
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import config

class SessionManager:
    """Manages user session data and progress tracking"""
    
    def __init__(self):
        self.initialize_session()
    
    def initialize_session(self):
        """Initialize session state variables"""
        if "quiz_history" not in st.session_state:
            st.session_state.quiz_history = []
        
        if "study_stats" not in st.session_state:
            st.session_state.study_stats = {
                "topics_studied": [],
                "total_quizzes": 0,
                "total_questions_answered": 0,
                "correct_answers": 0,
                "study_time_minutes": 0,
                "last_session": None
            }
        
        if "current_quiz" not in st.session_state:
            st.session_state.current_quiz = None
        
        if "completed_topics" not in st.session_state:
            st.session_state.completed_topics = []
        
        if "revision_schedule" not in st.session_state:
            st.session_state.revision_schedule = []
    
    def record_quiz_attempt(self, topic: str, difficulty: str, 
                           score: int, total: int, quiz_type: str):
        """Record a quiz attempt"""
        attempt = {
            "timestamp": datetime.now().isoformat(),
            "topic": topic,
            "difficulty": difficulty,
            "score": score,
            "total": total,
            "percentage": round((score / total * 100), 2) if total > 0 else 0,
            "quiz_type": quiz_type
        }
        
        st.session_state.quiz_history.append(attempt)
        st.session_state.study_stats["total_quizzes"] += 1
        st.session_state.study_stats["total_questions_answered"] += total
        st.session_state.study_stats["correct_answers"] += score
    
    def add_topic_studied(self, topic: str):
        """Add a topic to studied topics"""
        if topic not in st.session_state.study_stats["topics_studied"]:
            st.session_state.study_stats["topics_studied"].append(topic)
            st.session_state.study_stats["last_session"] = datetime.now().isoformat()
    
    def mark_topic_completed(self, topic: str):
        """Mark a topic as completed"""
        if topic not in st.session_state.completed_topics:
            st.session_state.completed_topics.append(topic)
    
    def get_study_statistics(self) -> Dict[str, Any]:
        """Get comprehensive study statistics"""
        stats = st.session_state.study_stats.copy()
        
        # Calculate accuracy
        if stats["total_questions_answered"] > 0:
            stats["accuracy"] = round(
                (stats["correct_answers"] / stats["total_questions_answered"]) * 100, 2
            )
        else:
            stats["accuracy"] = 0
        
        # Add quiz history count
        stats["quiz_attempts"] = len(st.session_state.quiz_history)
        
        return stats
    
    def get_recent_quizzes(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent quiz attempts"""
        return st.session_state.quiz_history[-limit:][::-1]  # Reverse to show latest first
    
    def export_session_data(self, filename: str = None) -> str:
        """
        Export session data to JSON file
        
        Args:
            filename: Optional custom filename
        
        Returns:
            Path to exported file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"study_session_{timestamp}.json"
        
        filepath = config.SESSION_DATA_DIR / filename
        
        export_data = {
            "export_date": datetime.now().isoformat(),
            "study_stats": st.session_state.study_stats,
            "quiz_history": st.session_state.quiz_history,
            "completed_topics": st.session_state.completed_topics,
            "revision_schedule": st.session_state.revision_schedule
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def import_session_data(self, filepath: str):
        """Import session data from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        st.session_state.study_stats = data.get("study_stats", {})
        st.session_state.quiz_history = data.get("quiz_history", [])
        st.session_state.completed_topics = data.get("completed_topics", [])
        st.session_state.revision_schedule = data.get("revision_schedule", [])
    
    def reset_session(self):
        """Reset all session data"""
        st.session_state.quiz_history = []
        st.session_state.study_stats = {
            "topics_studied": [],
            "total_quizzes": 0,
            "total_questions_answered": 0,
            "correct_answers": 0,
            "study_time_minutes": 0,
            "last_session": None
        }
        st.session_state.current_quiz = None
        st.session_state.completed_topics = []
        st.session_state.revision_schedule = []
    
    def get_performance_by_difficulty(self) -> Dict[str, Dict[str, float]]:
        """Analyze performance by difficulty level"""
        performance = {level: {"total": 0, "correct": 0, "accuracy": 0} 
                      for level in config.DIFFICULTY_LEVELS}
        
        for attempt in st.session_state.quiz_history:
            difficulty = attempt.get("difficulty", "Medium")
            if difficulty in performance:
                performance[difficulty]["total"] += attempt["total"]
                performance[difficulty]["correct"] += attempt["score"]
        
        # Calculate accuracy for each difficulty
        for level in performance:
            if performance[level]["total"] > 0:
                performance[level]["accuracy"] = round(
                    (performance[level]["correct"] / performance[level]["total"]) * 100, 2
                )
        
        return performance
    
    def get_performance_by_topic(self) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by topic"""
        topics = {}
        
        for attempt in st.session_state.quiz_history:
            topic = attempt.get("topic", "Unknown")
            if topic not in topics:
                topics[topic] = {"attempts": 0, "total": 0, "correct": 0, "accuracy": 0}
            
            topics[topic]["attempts"] += 1
            topics[topic]["total"] += attempt["total"]
            topics[topic]["correct"] += attempt["score"]
        
        # Calculate accuracy for each topic
        for topic in topics:
            if topics[topic]["total"] > 0:
                topics[topic]["accuracy"] = round(
                    (topics[topic]["correct"] / topics[topic]["total"]) * 100, 2
                )
        
        return topics
