
from flask import Blueprint, render_template
from app.database import get_all_questions

main = Blueprint("main", __name__)

@main.route("/")
def home():
    questions = get_all_questions()

    return render_template(
        "index.html",
        questions=questions
    )
