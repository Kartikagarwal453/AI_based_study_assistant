"""
Study planner and spaced repetition module
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import config

class StudyPlanner:
    """Generates personalized study plans and manages spaced repetition"""
    
    def __init__(self, llm, retriever):
        self.llm = llm
        self.retriever = retriever
    
    def format_docs(self, docs):
        """Format retrieved documents into context string"""
        return "\n\n".join(doc.page_content for doc in docs)
    
    def generate_study_plan(self, exam_date: str, topics: List[str], 
                           current_date: str = None) -> str:
        """
        Generate a personalized study plan
        
        Args:
            exam_date: Target exam date (YYYY-MM-DD)
            topics: List of topics to cover
            current_date: Current date (defaults to today)
        
        Returns:
            Formatted study plan
        """
        if current_date is None:
            current_date = datetime.now().strftime("%Y-%m-%d")
        
        # Calculate days until exam
        exam_dt = datetime.strptime(exam_date, "%Y-%m-%d")
        current_dt = datetime.strptime(current_date, "%Y-%m-%d")
        days_remaining = (exam_dt - current_dt).days
        
        topics_str = ", ".join(topics)
        
        prompt = ChatPromptTemplate.from_template(
            """You are an expert study planner for competitive exams. Create a detailed study plan.

Current Date: {current_date}
Exam Date: {exam_date}
Days Remaining: {days_remaining}
Topics to Cover: {topics}

Create a comprehensive study plan with:
1. Daily schedule with specific topics
2. Time allocation for each topic
3. Regular revision sessions (spaced repetition)
4. Practice test schedule
5. Last week revision strategy

Make the plan realistic and achievable. Include buffer days for revision.

Study Plan:"""
        )
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "current_date": current_date,
            "exam_date": exam_date,
            "days_remaining": days_remaining,
            "topics": topics_str
        })
        
        return result
    
    def get_revision_schedule(self, topic: str, learned_date: str = None) -> Dict[str, Any]:
        """
        Generate spaced repetition schedule for a topic
        
        Args:
            topic: Topic name
            learned_date: Date when topic was first learned
        
        Returns:
            Dictionary with revision dates
        """
        if learned_date is None:
            learned_date = datetime.now()
        else:
            learned_date = datetime.strptime(learned_date, "%Y-%m-%d")
        
        # Spaced repetition intervals: 1 day, 3 days, 7 days, 14 days, 30 days
        intervals = [1, 3, 7, 14, 30]
        
        revision_schedule = {
            "topic": topic,
            "first_learned": learned_date.strftime("%Y-%m-%d"),
            "revision_dates": []
        }
        
        for interval in intervals:
            revision_date = learned_date + timedelta(days=interval)
            revision_schedule["revision_dates"].append({
                "date": revision_date.strftime("%Y-%m-%d"),
                "days_after": interval,
                "status": "pending"
            })
        
        return revision_schedule
    
    def generate_topic_summary(self, topic: str) -> str:
        """
        Generate a concise summary of a topic for quick revision
        
        Args:
            topic: Topic to summarize
        
        Returns:
            Formatted summary
        """
        prompt = ChatPromptTemplate.from_template(
            """You are an expert educator. Based on the following context, create a concise summary 
of the topic for quick revision.

Context:
{context}

Topic: {topic}

Create a summary with:
1. Key Concepts (bullet points)
2. Important Formulas/Definitions
3. Common Mistakes to Avoid
4. Quick Tips for Exam

Summary:"""
        )
        
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "topic": topic
        })
        
        return result
    
    def suggest_next_topics(self, completed_topics: List[str], 
                           all_topics: List[str]) -> List[str]:
        """
        Suggest next topics to study based on completed topics
        
        Args:
            completed_topics: List of completed topics
            all_topics: List of all topics in syllabus
        
        Returns:
            List of suggested next topics
        """
        remaining_topics = [t for t in all_topics if t not in completed_topics]
        
        # Simple strategy: return next 3 topics
        # Can be enhanced with dependency analysis
        return remaining_topics[:config.TOPICS_PER_DAY]
    
    def calculate_progress(self, completed_topics: List[str], 
                          total_topics: List[str]) -> Dict[str, Any]:
        """
        Calculate study progress
        
        Args:
            completed_topics: List of completed topics
            total_topics: List of all topics
        
        Returns:
            Progress statistics
        """
        total = len(total_topics)
        completed = len(completed_topics)
        percentage = (completed / total * 100) if total > 0 else 0
        
        return {
            "total_topics": total,
            "completed_topics": completed,
            "remaining_topics": total - completed,
            "progress_percentage": round(percentage, 2),
            "topics_completed": completed_topics,
            "topics_remaining": [t for t in total_topics if t not in completed_topics]
        }
