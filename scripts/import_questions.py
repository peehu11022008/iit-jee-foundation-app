
import csv
import sys
import sqlite3
from pathlib import Path

# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Allow Python to access the app folder
sys.path.insert(0, str(PROJECT_ROOT))

# Import our existing database functions
from app.database import insert_question, get_all_questions


# CSV file location
CSV_FILE = PROJECT_ROOT / "data" / "questions.csv"

# All required CSV columns
REQUIRED_COLUMNS = [
    "class_level",
    "subject",
    "chapter",
    "concept_tag",
    "difficulty",
    "question_text",
    "option_a",
    "option_b",
    "option_c",
    "option_d",
    "correct_option",
    "solution_steps"
]

# Allowed values
VALID_CLASSES = {8, 9, 10}

VALID_SUBJECTS = {
    "physics",
    "chemistry",
    "mathematics"
}

VALID_DIFFICULTIES = {
    "easy",
    "medium",
    "hard"
}

VALID_OPTIONS = {"A", "B", "C", "D"}


def question_key(question):
    """Create a key to identify an existing question."""

    return (
        int(question["class_level"]),
        str(question["subject"]).strip().lower(),
        str(question["chapter"]).strip().lower(),
        str(question["question_text"]).strip().lower()
    )


def validate_question(row, line_number):
    """Check whether a CSV question contains valid information."""

    question = {}

    # Check for empty required fields
    for column in REQUIRED_COLUMNS:
        value = (row.get(column) or "").strip()

        if not value:
            return None, f"Line {line_number}: '{column}' is missing."

        question[column] = value

    # Check class level
    try:
        question["class_level"] = int(question["class_level"])
    except ValueError:
        return None, f"Line {line_number}: Class level must be a number."

    if question["class_level"] not in VALID_CLASSES:
        return None, f"Line {line_number}: Class must be 8, 9 or 10."

    # Check subject
    question["subject"] = question["subject"].strip().title()

    if question["subject"].lower() not in VALID_SUBJECTS:
        return None, f"Line {line_number}: Invalid subject."

    # Check difficulty
    question["difficulty"] = question["difficulty"].strip().title()

    if question["difficulty"].lower() not in VALID_DIFFICULTIES:
        return None, f"Line {line_number}: Difficulty must be Easy, Medium or Hard."

    # Check correct answer
    question["correct_option"] = question["correct_option"].strip().upper()

    if question["correct_option"] not in VALID_OPTIONS:
        return None, f"Line {line_number}: Correct option must be A, B, C or D."

    return question, None


def import_questions():
    """Read, validate and insert questions from the CSV file."""

    if not CSV_FILE.exists():
        print("ERROR: questions.csv was not found.")
        return

    inserted = 0
    skipped = 0
    errors = []

    try:
        # Load existing questions to prevent repeated imports
        existing_questions = get_all_questions()

        existing_keys = {
            question_key(question)
            for question in existing_questions
        }

        with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:

            reader = csv.DictReader(file)

            # Check CSV headings
            if reader.fieldnames is None:
                print("ERROR: The CSV file is empty.")
                return

            missing_columns = [
                column for column in REQUIRED_COLUMNS
                if column not in reader.fieldnames
            ]

            if missing_columns:
                print("ERROR: Missing CSV columns:")
                for column in missing_columns:
                    print("-", column)
                return

            # Read each question
            for line_number, row in enumerate(reader, start=2):

                # Ignore completely empty rows
                if not any((value or "").strip() for value in row.values()
                           if value is not None):
                    continue

                question, error = validate_question(row, line_number)

                if error:
                    print(error)
                    errors.append(error)
                    skipped += 1
                    continue

                # Check for duplicate questions
                key = question_key(question)

                if key in existing_keys:
                    print(f"Line {line_number}: Duplicate question skipped.")
                    skipped += 1
                    continue

                # Insert into SQLite
                insert_question(question)

                existing_keys.add(key)
                inserted += 1

        print("\nIMPORT SUMMARY")
        print("-------------------------")
        print("Questions inserted:", inserted)
        print("Questions skipped:", skipped)
        print("Validation errors:", len(errors))
        print("-------------------------")

    except (OSError, csv.Error) as error:
        print("CSV FILE ERROR:", error)

    except sqlite3.Error as error:
        print("DATABASE ERROR:", error)


if __name__ == "__main__":
    import_questions()
