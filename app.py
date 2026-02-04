from flask import Flask, render_template, request, session, redirect, url_for
import json
import random
import os

from evaluator.bert_similarity import evaluate_answer_bert
from evaluator.similarity import generate_feedback
from evaluator.resume_parser import extract_text_from_pdf, extract_skills

app = Flask(__name__)
app.secret_key = "ai_interview_secret"


# ================= DEFAULT QUESTION LOADER =================
def load_default_questions():
    with open("questions/python.json", "r", encoding="utf-8") as f:
        return json.load(f)


# ================= MAIN INTERVIEW ROUTE =================
@app.route("/", methods=["GET", "POST"])
def index():

    # 🔐 Safety: ensure session always has questions
    if "questions" not in session or not session["questions"]:
        session["questions"] = random.sample(load_default_questions(), 3)
        session["current"] = 0
        session["scores"] = []

    questions = session["questions"]
    current = session["current"]

    # 🏁 Interview finished
    if current >= len(questions):
        final_score = round(sum(session["scores"]) / len(session["scores"]), 2)
        session.clear()
        return render_template("result.html", final_score=final_score)

    question = questions[current]
    score = None
    feedback = None

    # 📝 When answer submitted
    if request.method == "POST":
        user_answer = request.form.get("answer", "")

        score = evaluate_answer_bert(user_answer, question["answer"])
        feedback = generate_feedback(score)

        session["scores"].append(score)
        session["current"] += 1

        return redirect(url_for("index"))

    return render_template(
        "index.html",
        question=question["question"],
        score=score,
        feedback=feedback,
        progress=f"{current + 1}/{len(questions)}"
    )


# ================= RESUME UPLOAD ROUTE =================
@app.route("/upload", methods=["GET", "POST"])
def upload_resume():

    if request.method == "POST":

        # ❗ Check file exists
        if "resume" not in request.files:
            return "No file uploaded"

        file = request.files["resume"]

        # ❗ Empty filename
        if file.filename == "":
            return "No file selected"

        # 📄 Save resume
        path = "resume.pdf"
        file.save(path)

        # 🔍 Extract text
        text = extract_text_from_pdf(path)

        print("===== TEXT LENGTH =====", len(text))

        # 🔍 Extract skills
        skills = extract_skills(text)

        print("===== SKILLS FOUND =====", skills)

        questions = []

        # 📚 Load skill question bank
        if os.path.exists("questions/skill_questions.json"):
            with open("questions/skill_questions.json", "r", encoding="utf-8") as f:
                qbank = json.load(f)

            for skill in skills:
                if skill in qbank:
                    for q in qbank[skill]:
                        questions.append({
                            "question": q,
                            "answer": f"Relevant explanation of {q}"
                        })

        print("===== GENERATED QUESTIONS =====", questions)

        # 🛟 HARD FALLBACK → default questions if nothing generated
        if not questions:
            print("⚠ Using DEFAULT Python questions")
            questions = load_default_questions()

        # 🔐 Store in session safely
        session["questions"] = questions[:3]
        session["current"] = 0
        session["scores"] = []

        return redirect(url_for("index"))

    # GET request → show upload page
    return render_template("upload.html")


# ================= APP RUN =================
if __name__ == "__main__":
    app.run(debug=True)