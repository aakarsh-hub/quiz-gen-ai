"""
QuizGen AI - Intelligent quiz generation from any text source.
Supports URLs, PDFs, plain text, and Markdown documents.
Uses LangChain + OpenAI to generate structured, pedagogically sound quizzes.
"""

import os
import json
import uuid
from typing import Optional
from dataclasses import dataclass, asdict
from enum import Enum

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_community.document_loaders import WebBaseLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.pydantic_v1 import BaseModel, Field as PydanticField
from typing import List


class QuestionType(str, Enum):
    MCQ = "multiple_choice"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    FILL_BLANK = "fill_in_blank"


class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


@dataclass
class Question:
    id: str
    question: str
    question_type: str
    options: list[str]
    correct_answer: str
    explanation: str
    difficulty: str
    topic_tag: str
    bloom_level: str  # remember, understand, apply, analyze, evaluate, create


@dataclass
class Quiz:
    quiz_id: str
    title: str
    source: str
    difficulty: str
    questions: list[Question]
    total_questions: int
    estimated_minutes: int
    learning_objectives: list[str]
    metadata: dict


# Pydantic schema for LLM output parsing
class QuestionSchema(BaseModel):
    question: str = PydanticField(description="The quiz question text")
    question_type: str = PydanticField(description="Type: multiple_choice, true_false, short_answer, fill_in_blank")
    options: List[str] = PydanticField(description="Answer options (empty list for short_answer)")
    correct_answer: str = PydanticField(description="The correct answer")
    explanation: str = PydanticField(description="Explanation of why the answer is correct")
    difficulty: str = PydanticField(description="beginner, intermediate, or advanced")
    topic_tag: str = PydanticField(description="Short topic category tag")
    bloom_level: str = PydanticField(description="Bloom's taxonomy level")


class QuizSchema(BaseModel):
    title: str = PydanticField(description="Descriptive quiz title")
    learning_objectives: List[str] = PydanticField(description="What students will learn")
    questions: List[QuestionSchema] = PydanticField(description="List of questions")


class QuizGenerator:
    """
    Main quiz generation engine. Supports:
    - URL scraping → quiz
    - PDF → quiz
    - Raw text → quiz
    - Topic-based generation (no source needed)
    """

    def __init__(self, model: str = "gpt-4o", temperature: float = 0.4):
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY"),
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=4000,
            chunk_overlap=400,
        )

    def _load_from_url(self, url: str) -> str:
        """Scrape and extract text content from a URL."""
        loader = WebBaseLoader(url)
        docs = loader.load()
        return "\n\n".join(doc.page_content for doc in docs)[:8000]

    def _load_from_pdf(self, pdf_path: str) -> str:
        """Extract text from a PDF file."""
        loader = PyPDFLoader(pdf_path)
        docs = loader.load()
        return "\n\n".join(doc.page_content for doc in docs)[:8000]

    def _generate_from_content(
        self,
        content: str,
        num_questions: int,
        difficulty: DifficultyLevel,
        question_types: list[QuestionType],
        source_label: str,
    ) -> Quiz:
        """Core generation logic — takes content string and returns Quiz."""

        type_distribution = ", ".join([qt.value for qt in question_types])
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert instructional designer and quiz creator.
Generate pedagogically sound quiz questions based on provided content.
Follow Bloom's taxonomy. Ensure questions test understanding, not just recall.
Return valid JSON matching the schema exactly."""),
            ("human", """
Generate a {num_questions}-question quiz from the following content.

CONTENT:
{content}

REQUIREMENTS:
- Difficulty: {difficulty}
- Question types to include: {types}
- Mix Bloom's levels: remember (20%), understand (30%), apply (30%), analyze (20%)
- Make distractors plausible (not obviously wrong)
- Explanations must be educational, not just "that's correct"
- For fill_in_blank: use _____ to mark blanks in the question text
- For true_false: options must be exactly ["True", "False"]

Return JSON with this structure:
{{
  "title": "Quiz title based on content",
  "learning_objectives": ["objective 1", "objective 2", "objective 3"],
  "questions": [
    {{
      "question": "question text",
      "question_type": "multiple_choice",
      "options": ["A) option1", "B) option2", "C) option3", "D) option4"],
      "correct_answer": "A) option1",
      "explanation": "detailed explanation",
      "difficulty": "intermediate",
      "topic_tag": "topic name",
      "bloom_level": "understand"
    }}
  ]
}}
"""),
        ])

        chain = prompt | self.llm | JsonOutputParser()
        result = chain.invoke({
            "num_questions": num_questions,
            "content": content,
            "difficulty": difficulty.value,
            "types": type_distribution,
        })

        questions = [
            Question(
                id=f"q_{i+1}_{uuid.uuid4().hex[:6]}",
                question=q["question"],
                question_type=q["question_type"],
                options=q.get("options", []),
                correct_answer=q["correct_answer"],
                explanation=q["explanation"],
                difficulty=q.get("difficulty", difficulty.value),
                topic_tag=q.get("topic_tag", "general"),
                bloom_level=q.get("bloom_level", "understand"),
            )
            for i, q in enumerate(result["questions"])
        ]

        return Quiz(
            quiz_id=f"quiz_{uuid.uuid4().hex[:10]}",
            title=result.get("title", "Generated Quiz"),
            source=source_label,
            difficulty=difficulty.value,
            questions=questions,
            total_questions=len(questions),
            estimated_minutes=len(questions) * 2,
            learning_objectives=result.get("learning_objectives", []),
            metadata={"model": self.llm.model_name, "source": source_label},
        )

    def from_text(
        self,
        text: str,
        num_questions: int = 10,
        difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
        question_types: Optional[list[QuestionType]] = None,
    ) -> Quiz:
        """Generate a quiz from plain text or Markdown."""
        if question_types is None:
            question_types = [QuestionType.MCQ, QuestionType.TRUE_FALSE, QuestionType.SHORT_ANSWER]
        return self._generate_from_content(text, num_questions, difficulty, question_types, "text_input")

    def from_url(
        self,
        url: str,
        num_questions: int = 10,
        difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
        question_types: Optional[list[QuestionType]] = None,
    ) -> Quiz:
        """Scrape a URL and generate a quiz from its content."""
        if question_types is None:
            question_types = [QuestionType.MCQ, QuestionType.TRUE_FALSE, QuestionType.FILL_BLANK]
        content = self._load_from_url(url)
        return self._generate_from_content(content, num_questions, difficulty, question_types, url)

    def from_pdf(
        self,
        pdf_path: str,
        num_questions: int = 15,
        difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
        question_types: Optional[list[QuestionType]] = None,
    ) -> Quiz:
        """Generate a quiz from a PDF document."""
        if question_types is None:
            question_types = [QuestionType.MCQ, QuestionType.SHORT_ANSWER, QuestionType.FILL_BLANK]
        content = self._load_from_pdf(pdf_path)
        return self._generate_from_content(content, num_questions, difficulty, question_types, pdf_path)

    def from_topic(
        self,
        topic: str,
        subject: str = "general",
        grade_level: int = 10,
        num_questions: int = 10,
        difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
    ) -> Quiz:
        """Generate a quiz purely from a topic name — no source document needed."""
        content = f"""Topic: {topic}
Subject: {subject}
Grade Level: {grade_level}
Generate educational content and questions about this topic at grade {grade_level} level."""
        return self._generate_from_content(
            content, num_questions, difficulty,
            [QuestionType.MCQ, QuestionType.TRUE_FALSE, QuestionType.SHORT_ANSWER],
            f"topic:{topic}"
        )
