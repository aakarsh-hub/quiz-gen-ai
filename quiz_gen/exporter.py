"""
Exporters: Convert Quiz objects to JSON, CSV, Markdown, HTML, and Anki formats.
"""

import json
import csv
import io
from dataclasses import asdict
from quiz_gen.generator import Quiz


def to_json(quiz: Quiz, indent: int = 2) -> str:
    """Export quiz to formatted JSON string."""
    data = asdict(quiz)
    return json.dumps(data, indent=indent, ensure_ascii=False)


def to_csv(quiz: Quiz) -> str:
    """Export quiz questions to CSV (compatible with Google Forms import)."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Question", "Type", "Option A", "Option B", "Option C", "Option D",
                     "Correct Answer", "Explanation", "Difficulty", "Topic", "Bloom's Level"])
    for q in quiz.questions:
        opts = q.options + [""] * 4
        writer.writerow([
            q.question, q.question_type,
            opts[0], opts[1], opts[2], opts[3],
            q.correct_answer, q.explanation, q.difficulty,
            q.topic_tag, q.bloom_level,
        ])
    return output.getvalue()


def to_markdown(quiz: Quiz) -> str:
    """Export quiz to a clean Markdown document."""
    lines = [
        f"# {quiz.title}",
        f"",
        f"**Source:** {quiz.source}  ",
        f"**Difficulty:** {quiz.difficulty.title()}  ",
        f"**Estimated Time:** {quiz.estimated_minutes} minutes  ",
        f"**Total Questions:** {quiz.total_questions}",
        f"",
        f"## Learning Objectives",
        "",
    ]
    for obj in quiz.learning_objectives:
        lines.append(f"- {obj}")

    lines += ["", "---", "", "## Questions", ""]

    for i, q in enumerate(quiz.questions, 1):
        lines.append(f"### Q{i}. {q.question}")
        lines.append(f"*Type: {q.question_type} | Difficulty: {q.difficulty} | Bloom's: {q.bloom_level}*")
        lines.append("")
        if q.options:
            for opt in q.options:
                marker = "✅" if opt == q.correct_answer else "  "
                lines.append(f"{marker} {opt}")
        lines += [
            "",
            f"**Correct Answer:** {q.correct_answer}",
            f"**Explanation:** {q.explanation}",
            f"**Topic:** `{q.topic_tag}`",
            "",
            "---",
            "",
        ]
    return "\n".join(lines)


def to_html(quiz: Quiz) -> str:
    """Export quiz to a self-contained interactive HTML page."""
    questions_js = json.dumps([asdict(q) for q in quiz.questions])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{quiz.title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f8fafc; color: #1e293b; }}
  .container {{ max-width: 720px; margin: 0 auto; padding: 2rem 1rem; }}
  h1 {{ font-size: 1.5rem; font-weight: 700; color: #4f46e5; margin-bottom: 0.5rem; }}
  .meta {{ color: #64748b; font-size: 0.875rem; margin-bottom: 2rem; }}
  .question {{ background: white; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; border: 1px solid #e2e8f0; }}
  .question h3 {{ font-size: 1rem; font-weight: 600; margin-bottom: 1rem; }}
  .option {{ display: block; width: 100%; text-align: left; padding: 0.75rem 1rem; border: 1px solid #e2e8f0; border-radius: 8px; margin-bottom: 0.5rem; cursor: pointer; background: white; font-size: 0.9rem; transition: all 0.15s; }}
  .option:hover {{ background: #f1f5f9; border-color: #4f46e5; }}
  .option.correct {{ background: #dcfce7; border-color: #16a34a; color: #15803d; }}
  .option.wrong {{ background: #fee2e2; border-color: #dc2626; color: #dc2626; }}
  .explanation {{ margin-top: 1rem; padding: 0.75rem; background: #f0f9ff; border-radius: 8px; font-size: 0.85rem; color: #0369a1; display: none; }}
  .badge {{ display: inline-block; padding: 0.2rem 0.5rem; border-radius: 9999px; font-size: 0.7rem; font-weight: 600; }}
  .score-box {{ background: white; border-radius: 12px; padding: 2rem; text-align: center; border: 1px solid #e2e8f0; margin-bottom: 2rem; display: none; }}
  .score-num {{ font-size: 3rem; font-weight: 800; color: #4f46e5; }}
  button.submit {{ background: #4f46e5; color: white; border: none; padding: 0.75rem 2rem; border-radius: 8px; font-size: 1rem; font-weight: 600; cursor: pointer; margin-top: 1rem; }}
  button.submit:hover {{ background: #4338ca; }}
</style>
</head>
<body>
<div class="container">
  <h1>{quiz.title}</h1>
  <p class="meta">⏱ {quiz.estimated_minutes} min · 📚 {quiz.total_questions} questions · 🎯 {quiz.difficulty.title()}</p>
  <div id="score-box" class="score-box">
    <div class="score-num" id="score-val">0%</div>
    <p id="score-msg" style="color:#64748b;margin-top:0.5rem"></p>
  </div>
  <div id="quiz-container"></div>
  <button class="submit" onclick="submitQuiz()">Submit Quiz</button>
</div>
<script>
const questions = {questions_js};
const container = document.getElementById('quiz-container');
const userAnswers = {{}};

questions.forEach((q, i) => {{
  const div = document.createElement('div');
  div.className = 'question';
  div.innerHTML = `<h3>Q${{i+1}}. ${{q.question}}</h3>`;
  if (q.options && q.options.length) {{
    q.options.forEach(opt => {{
      const btn = document.createElement('button');
      btn.className = 'option';
      btn.textContent = opt;
      btn.onclick = () => {{ userAnswers[q.id] = opt; document.querySelectorAll(`[data-qid="${{q.id}}"]`).forEach(b => b.style.fontWeight = ''); btn.style.fontWeight = '700'; }};
      btn.setAttribute('data-qid', q.id);
      div.appendChild(btn);
    }});
  } else {{
    const inp = document.createElement('input');
    inp.type = 'text'; inp.placeholder = 'Type your answer...';
    inp.style.cssText = 'width:100%;padding:0.75rem;border:1px solid #e2e8f0;border-radius:8px;font-size:0.9rem;';
    inp.oninput = () => {{ userAnswers[q.id] = inp.value; }};
    div.appendChild(inp);
  }}
  const exp = document.createElement('div');
  exp.className = 'explanation';
  exp.id = `exp-${{q.id}}`;
  exp.innerHTML = `<strong>✅ Correct:</strong> ${{q.correct_answer}}<br><strong>💡 Explanation:</strong> ${{q.explanation}}`;
  div.appendChild(exp);
  container.appendChild(div);
}});

function submitQuiz() {{
  let correct = 0;
  questions.forEach(q => {{
    const answer = userAnswers[q.id] || '';
    const isCorrect = answer.trim().toLowerCase() === q.correct_answer.trim().toLowerCase();
    if (isCorrect) correct++;
    document.getElementById(`exp-${{q.id}}`).style.display = 'block';
    document.querySelectorAll(`[data-qid="${{q.id}}"]`).forEach(btn => {{
      if (btn.textContent === q.correct_answer) btn.className = 'option correct';
      else if (btn.textContent === answer && !isCorrect) btn.className = 'option wrong';
    }});
  }});
  const pct = Math.round(correct / questions.length * 100);
  const box = document.getElementById('score-box');
  box.style.display = 'block';
  document.getElementById('score-val').textContent = pct + '%';
  document.getElementById('score-msg').textContent = `${{correct}} / ${{questions.length}} correct · ${{pct >= 70 ? '🎉 Great job!' : '📚 Keep studying!'}}`;
  box.scrollIntoView({{behavior: 'smooth'}});
}}
</script>
</body>
</html>"""


def save_quiz(quiz: Quiz, output_dir: str = "outputs", formats: list[str] = None):
    """Save quiz in multiple formats to the output directory."""
    import os
    os.makedirs(output_dir, exist_ok=True)
    if formats is None:
        formats = ["json", "csv", "markdown", "html"]

    saved = []
    base = os.path.join(output_dir, quiz.quiz_id)

    if "json" in formats:
        path = f"{base}.json"
        with open(path, "w") as f:
            f.write(to_json(quiz))
        saved.append(path)

    if "csv" in formats:
        path = f"{base}.csv"
        with open(path, "w") as f:
            f.write(to_csv(quiz))
        saved.append(path)

    if "markdown" in formats:
        path = f"{base}.md"
        with open(path, "w") as f:
            f.write(to_markdown(quiz))
        saved.append(path)

    if "html" in formats:
        path = f"{base}.html"
        with open(path, "w") as f:
            f.write(to_html(quiz))
        saved.append(path)

    return saved
