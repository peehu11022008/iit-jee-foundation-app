
from flask import Blueprint, render_template, request

from app.database import (
    get_all_questions,
    get_filtered_questions,
    get_question_by_id,
    get_filter_options,
    record_attempt
)

main = Blueprint("main", __name__)


# Homepage: Display all questions
@main.route("/")
def home():

    questions = get_all_questions()

    return render_template(
        "index.html",
        questions=questions
    )


# Practice page: Display filtered questions
@main.route("/practice")
def practice():

    # Receive filter values from the URL
    class_level = request.args.get("class_level", type=int)
    subject = request.args.get("subject")
    chapter = request.args.get("chapter")
    concept_tag = request.args.get("concept_tag")

    # Remove unnecessary spaces
    subject = subject.strip() if subject else None
    chapter = chapter.strip() if chapter else None
    concept_tag = concept_tag.strip() if concept_tag else None

    # Get all available dropdown options
    filter_options = get_filter_options()

    # Apply the selected filters
    if class_level is not None and class_level not in (8, 9, 10):
        questions = []
    else:
        questions = get_filtered_questions(
            class_level=class_level,
            subject=subject,
            chapter=chapter,
            concept_tag=concept_tag
        )

    return render_template(
        "practice.html",
        questions=questions,
        filter_options=filter_options,
        selected_class=class_level,
        selected_subject=subject,
        selected_chapter=chapter,
        selected_concept=concept_tag
    )


# Receive and check submitted answers
@main.route("/submit-answer", methods=["POST"])
def submit_answer():
    question_id = request.form.get("question_id", type=int)
    selected_option = request.form.get("selected_option")

    if question_id is None or selected_option not in ["A", "B", "C", "D"]:
        return "Invalid answer submission.", 400

    question = get_question_by_id(question_id)

    if question is None:
        return "Question not found.", 404

    is_correct = selected_option == question["correct_option"]

    record_attempt(
        question_id,
        selected_option,
        is_correct
    )

    return render_template(
        "answer_submitted.html",
        question=question,
        selected_option=selected_option,
        is_correct=is_correct
    )
