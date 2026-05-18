# 🎯 QuizGen AI

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![LangChain](https://img.shields.io/badge/LangChain-0.2-green.svg)](https://langchain.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-orange.svg)](https://openai.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Turn any URL, PDF, or document into a pedagogically sound, multi-format quiz in seconds using LLMs.**

QuizGen AI uses LangChain + GPT-4o to intelligently extract key concepts from any learning material and generate high-quality quiz questions across multiple types, following **Bloom's Taxonomy** for educational effectiveness.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌐 **URL → Quiz** | Scrape any article/webpage and generate a quiz |
| 📄 **PDF → Quiz** | Extract content from PDFs (textbooks, research papers) |
| ✍️ **Text → Quiz** | Paste raw text or Markdown and generate instantly |
| 🎯 **Topic → Quiz** | No source needed — just give it a topic name |
| 🧠 **Bloom's Taxonomy** | Questions tagged by cognitive level (remember → create) |
| 📤 **Multi-Format Export** | JSON, CSV, Markdown, **interactive HTML** |
| ⚖️ **Adaptive Difficulty** | Beginner / Intermediate / Advanced modes |
| 🔀 **Mixed Question Types** | MCQ, True/False, Short Answer, Fill in the Blank |

---

## 🚀 Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/quiz-gen-ai.git
cd quiz-gen-ai

python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

### Generate Your First Quiz

```bash
# From a Wikipedia article
python main.py --url https://en.wikipedia.org/wiki/Machine_learning --questions 10

# From a topic (no document needed)
python main.py --topic "Photosynthesis" --subject biology --grade 9 --questions 8

# From a PDF textbook
python main.py --pdf textbook.pdf --difficulty advanced --questions 15

# Preview in terminal
python main.py --topic "World War II" --questions 5 --preview
```

---

## 📁 Output Formats

Each quiz is saved in multiple formats:

```
outputs/
├── quiz_a1b2c3d4e5.json      # Structured data (API-ready)
├── quiz_a1b2c3d4e5.csv       # Google Forms compatible
├── quiz_a1b2c3d4e5.md        # Readable Markdown
└── quiz_a1b2c3d4e5.html      # 🌐 Self-contained interactive quiz!
```

**The HTML export is a fully interactive quiz** — no server needed, just open in a browser!

---

## 💻 Python API

```python
from quiz_gen.generator import QuizGenerator, DifficultyLevel, QuestionType
from quiz_gen.exporter import save_quiz

gen = QuizGenerator()

# From URL
quiz = gen.from_url(
    "https://en.wikipedia.org/wiki/Photosynthesis",
    num_questions=10,
    difficulty=DifficultyLevel.INTERMEDIATE,
)

# From topic
quiz = gen.from_topic(
    topic="Quadratic Equations",
    subject="math",
    grade_level=10,
    num_questions=8,
    difficulty=DifficultyLevel.ADVANCED,
)

# Export
saved_files = save_quiz(quiz, output_dir="outputs", formats=["json", "html", "markdown"])
print(f"Quiz saved: {quiz.title} ({quiz.total_questions} questions)")
```

---

## 📚 How It Works

```
Source (URL/PDF/Text/Topic)
        ↓
  Content Extraction
  (WebBaseLoader / PyPDFLoader)
        ↓
  LangChain Prompt Chain
  (GPT-4o with JSON mode)
        ↓
  Question Generation
  (Bloom's taxonomy tagging)
        ↓
  Export: JSON / CSV / MD / HTML
```

---

## 🗺️ Roadmap

- [ ] Spaced repetition scheduler (SM-2)
- [ ] LMS export (SCORM, QTI format)
- [ ] Batch generation for entire textbooks
- [ ] Multi-language support
- [ ] Difficulty calibration via student feedback
- [ ] FastAPI REST wrapper

---

## 📄 License

MIT License
