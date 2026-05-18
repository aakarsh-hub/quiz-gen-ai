#!/usr/bin/env python3
"""
QuizGen AI - CLI entry point.
Generate quizzes from URLs, PDFs, text, or topics.

Usage:
  python main.py --url https://example.com/article --questions 10
  python main.py --pdf textbook.pdf --difficulty advanced --questions 15
  python main.py --topic "Photosynthesis" --subject biology --grade 9
  python main.py --text "paste your content here..." --questions 8
"""

import argparse
import os
import sys
from dotenv import load_dotenv
from quiz_gen.generator import QuizGenerator, DifficultyLevel, QuestionType
from quiz_gen.exporter import save_quiz, to_markdown

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="🎯 QuizGen AI — Generate quizzes from any source using LLMs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --url https://en.wikipedia.org/wiki/Machine_learning --questions 10
  python main.py --pdf lecture.pdf --difficulty advanced
  python main.py --topic "Linear Algebra" --subject math --grade 11 --questions 8
  python main.py --text "The mitochondria is the powerhouse..." --format html
        """
    )

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--url", help="URL to scrape for content")
    source.add_argument("--pdf", help="Path to PDF file")
    source.add_argument("--text", help="Raw text content")
    source.add_argument("--topic", help="Topic name (no source doc needed)")

    parser.add_argument("--subject", default="general", help="Subject area (with --topic)")
    parser.add_argument("--grade", type=int, default=10, help="Grade level 1-12 (with --topic)")
    parser.add_argument("--questions", type=int, default=10, help="Number of questions (default: 10)")
    parser.add_argument("--difficulty", choices=["beginner", "intermediate", "advanced"],
                        default="intermediate", help="Difficulty level")
    parser.add_argument("--types", nargs="+",
                        choices=["multiple_choice", "true_false", "short_answer", "fill_in_blank"],
                        help="Question types to include")
    parser.add_argument("--format", nargs="+", choices=["json", "csv", "markdown", "html"],
                        default=["json", "markdown", "html"], help="Output formats")
    parser.add_argument("--output-dir", default="outputs", help="Output directory (default: outputs)")
    parser.add_argument("--preview", action="store_true", help="Print quiz to terminal instead of saving")

    args = parser.parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY not set. Add it to your .env file.")
        sys.exit(1)

    difficulty = DifficultyLevel(args.difficulty)
    question_types = [QuestionType(t) for t in args.types] if args.types else None

    print(f"🤖 QuizGen AI starting...")
    gen = QuizGenerator()

    try:
        if args.url:
            print(f"🌐 Loading content from: {args.url}")
            quiz = gen.from_url(args.url, args.questions, difficulty, question_types)
        elif args.pdf:
            print(f"📄 Processing PDF: {args.pdf}")
            quiz = gen.from_pdf(args.pdf, args.questions, difficulty, question_types)
        elif args.text:
            print(f"📝 Processing text input ({len(args.text)} chars)...")
            quiz = gen.from_text(args.text, args.questions, difficulty, question_types)
        elif args.topic:
            print(f"🎯 Generating quiz on topic: {args.topic}")
            quiz = gen.from_topic(args.topic, args.subject, args.grade, args.questions, difficulty)

        if args.preview:
            print("\n" + "="*60)
            print(to_markdown(quiz))
        else:
            saved = save_quiz(quiz, args.output_dir, args.format)
            print(f"\n✅ Quiz generated: {quiz.title}")
            print(f"   Questions: {quiz.total_questions}")
            print(f"   Est. time: {quiz.estimated_minutes} minutes")
            print(f"   Difficulty: {quiz.difficulty}")
            print(f"\n📁 Saved files:")
            for path in saved:
                print(f"   → {path}")
            print(f"\n🌐 Open the HTML file in your browser for interactive quiz!")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
