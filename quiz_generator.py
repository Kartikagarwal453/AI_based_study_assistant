"""
Quiz and question generation module
"""
from typing import List, Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import config
import json
import re

class QuizGenerator:
    """Generates various types of quizzes and practice questions"""
    
    def __init__(self, llm, retriever):
        self.llm = llm
        self.retriever = retriever
    
    def format_docs(self, docs):
        """Format retrieved documents into context string"""
        return "\n\n".join(doc.page_content for doc in docs)
    
    def generate_mcq(self, topic: str, difficulty: str = "Medium", 
                     num_questions: int = config.DEFAULT_QUIZ_SIZE) -> str:
        """
        Generate Multiple Choice Questions
        
        Args:
            topic: Topic to generate questions about
            difficulty: Easy, Medium, or Hard
            num_questions: Number of questions to generate
        
        Returns:
            Formatted MCQ quiz as string
        """
        prompt = ChatPromptTemplate.from_template(
            """You are an expert quiz creator for competitive exams. Based ONLY on the following context, 
generate {num_questions} multiple-choice questions (MCQs) at {difficulty} difficulty level.

Context:
{context}

Requirements:
- Each question should have 4 options (A, B, C, D)
- Clearly mark the correct answer
- Include brief explanations for correct answers
- Questions should be at {difficulty} difficulty level
- Format each question clearly with numbering

Difficulty Guidelines:
- Easy: Direct recall, basic concepts
- Medium: Application of concepts, moderate reasoning
- Hard: Complex analysis, multi-step reasoning, edge cases

Generate the quiz now:"""
        )
        
        # Retrieve relevant context
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        # Generate quiz
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "num_questions": num_questions,
            "difficulty": difficulty
        })
        
        return result
    
    def generate_true_false(self, topic: str, num_questions: int = 5) -> str:
        """Generate True/False questions"""
        prompt = ChatPromptTemplate.from_template(
            """You are an expert quiz creator. Based ONLY on the following context, 
generate {num_questions} True/False questions.

Context:
{context}

Requirements:
- Each statement should be clear and unambiguous
- Mark the correct answer (True or False)
- Include brief explanations
- Mix of true and false statements

Generate the questions now:"""
        )
        
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "num_questions": num_questions
        })
        
        return result
    
    def generate_short_answer(self, topic: str, difficulty: str = "Medium", 
                             num_questions: int = 3) -> str:
        """Generate short answer questions"""
        prompt = ChatPromptTemplate.from_template(
            """You are an expert educator. Based ONLY on the following context, 
generate {num_questions} short answer questions at {difficulty} difficulty level.

Context:
{context}

Requirements:
- Questions should require 2-3 sentence answers
- Include model answers
- Questions should test understanding, not just recall
- Difficulty level: {difficulty}

Generate the questions now:"""
        )
        
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "num_questions": num_questions,
            "difficulty": difficulty
        })
        
        return result
    
    def generate_fill_blanks(self, topic: str, num_questions: int = 5) -> str:
        """Generate fill in the blanks questions"""
        prompt = ChatPromptTemplate.from_template(
            """You are an expert quiz creator. Based ONLY on the following context, 
generate {num_questions} fill-in-the-blank questions.

Context:
{context}

Requirements:
- Use _____ for blanks
- Each question should have 1-2 blanks
- Provide correct answers
- Questions should test key concepts and terminology

Generate the questions now:"""
        )
        
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "num_questions": num_questions
        })
        
        return result
    
    def generate_practice_questions(self, topic: str, difficulty: str = "Medium") -> str:
        """Generate open-ended practice questions"""
        prompt = ChatPromptTemplate.from_template(
            """You are an expert educator. Based ONLY on the following context, 
generate 3-4 open-ended practice questions at {difficulty} difficulty level to test deep understanding.

Context:
{context}

Requirements:
- Questions should encourage critical thinking
- Cover different aspects of the topic
- Suitable for exam preparation
- Difficulty level: {difficulty}

Generate the questions now:"""
        )
        
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "difficulty": difficulty
        })
        
        return result
    
    def generate_flashcards(self, topic: str, num_cards: int = 10) -> str:
        """Generate flashcards for quick revision"""
        prompt = ChatPromptTemplate.from_template(
            """You are an expert educator. Based ONLY on the following context, 
generate {num_cards} flashcards for quick revision.

Context:
{context}

Requirements:
- Format: Question on front, Answer on back
- Keep questions concise
- Answers should be brief but complete
- Cover key concepts and definitions
- Use this format:
  
  **Card 1**
  Front: [Question]
  Back: [Answer]

Generate the flashcards now:"""
        )
        
        docs = self.retriever.invoke(topic)
        context = self.format_docs(docs)
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "context": context,
            "num_cards": num_cards
        })
        
        return result
