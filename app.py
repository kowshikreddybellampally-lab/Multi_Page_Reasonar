import os
import tempfile
import time
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from parser import extract_and_store_text
from reasoner import generate_final_answer, get_relevant_sections
from tree import split_text_into_sections

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-this-development-secret")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")

    uploaded = request.files.get("file")
    questions = [q.strip() for q in request.form.get("questions", "").splitlines() if q.strip()]
    if not uploaded or not uploaded.filename:
        flash("Please choose a PDF file.")
        return redirect(url_for("index"))
    if not allowed_file(uploaded.filename):
        flash("Only PDF files are supported.")
        return redirect(url_for("index"))
    if not questions:
        flash("Enter at least one question.")
        return redirect(url_for("index"))

    safe_name = secure_filename(uploaded.filename) or "document.pdf"
    start = time.time()
    with tempfile.TemporaryDirectory(prefix="deepreason_") as workdir:
        pdf_path = os.path.join(workdir, safe_name)
        text_path = os.path.join(workdir, "extracted.txt")
        uploaded.save(pdf_path)
        try:
            text, _ = extract_and_store_text(pdf_path, text_path=text_path)
            if not text.strip():
                raise ValueError("No readable text was found in this PDF.")
            sections = split_text_into_sections(text)
            results = []
            for question in questions:
                relevant = get_relevant_sections(sections, question)
                answer, reasoning = generate_final_answer(relevant, question)
                results.append({
                    "question": question,
                    "answer": answer,
                    "reasoning": reasoning,
                    "relevant_sections": [
                        {"title": title, "content": content}
                        for title, content in relevant.items()
                    ],
                })
            return render_template(
                "result.html",
                results=results,
                total_sections=len(sections),
                processing_time=round(time.time() - start, 2),
                error=None,
            )
        except Exception as error:
            return render_template(
                "result.html", results=[], total_sections=0,
                processing_time=0, error=str(error)
            ), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
