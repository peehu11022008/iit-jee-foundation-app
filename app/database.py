
import sqlite3
from pathlib import Path


# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DATABASE_PATH = BASE_DIR / "questions.db"


# PART 1: Database connection
def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# PART 2: Create questions table
def create_questions_table():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_level INTEGER NOT NULL,
            subject TEXT NOT NULL,
            chapter TEXT NOT NULL,
            concept_tag TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_option TEXT NOT NULL,
            solution_steps TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

def create_attempts_table():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER NOT NULL,
            selected_option TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            attempted_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
    """)

    connection.commit()
    connection.close()

def init_db():
    create_questions_table()
    create_attempts_table()


# PART 3: Insert a question
def insert_question(question):
    connection = get_db_connection()

    cursor = connection.execute("""
        INSERT INTO questions (
            class_level, subject, chapter, concept_tag,
            difficulty, question_text,
            option_a, option_b, option_c, option_d,
            correct_option, solution_steps
        )
        VALUES (
            :class_level, :subject, :chapter, :concept_tag,
            :difficulty, :question_text,
            :option_a, :option_b, :option_c, :option_d,
            :correct_option, :solution_steps
        )
    """, question)

    connection.commit()
    question_id = cursor.lastrowid
    connection.close()

    return question_id


# PART 4: Retrieve all questions
def get_all_questions():
    connection = get_db_connection()

    questions = connection.execute("""
        SELECT * FROM questions
        ORDER BY id
    """).fetchall()

    connection.close()

    return questions


# PART 4: Retrieve one question
def get_question_by_id(question_id):
    connection = get_db_connection()

    question = connection.execute("""
        SELECT * FROM questions
        WHERE id = ?
    """, (question_id,)).fetchone()

    connection.close()

    return question

# PART 5: Retrieve questions using filters
def get_filtered_questions(
    class_level=None,
    subject=None,
    chapter=None,
    concept_tag=None
):
    connection = get_db_connection()

    query = "SELECT * FROM questions WHERE 1=1"
    parameters = []

    # Apply class filter
    if class_level is not None:
        query += " AND class_level = ?"
        parameters.append(class_level)

    # Apply subject filter
    if subject:
        query += " AND subject = ?"
        parameters.append(subject)

    # Apply chapter filter
    if chapter:
        query += " AND chapter = ?"
        parameters.append(chapter)

    # Apply concept filter
    if concept_tag:
        query += " AND concept_tag = ?"
        parameters.append(concept_tag)

    query += " ORDER BY id"

    questions = connection.execute(
        query,
        parameters
    ).fetchall()

    connection.close()

    return questions

# PART 6: Get available filter options
def get_filter_options():
    connection = get_db_connection()

    classes = connection.execute("""
        SELECT DISTINCT class_level
        FROM questions
        ORDER BY class_level
    """).fetchall()

    subjects = connection.execute("""
        SELECT DISTINCT subject
        FROM questions
        ORDER BY subject
    """).fetchall()

    chapters = connection.execute("""
        SELECT DISTINCT chapter
        FROM questions
        ORDER BY chapter
    """).fetchall()

    concepts = connection.execute("""
        SELECT DISTINCT concept_tag
        FROM questions
        ORDER BY concept_tag
    """).fetchall()

    connection.close()

    return {
        "classes": [row["class_level"] for row in classes],
        "subjects": [row["subject"] for row in subjects],
        "chapters": [row["chapter"] for row in chapters],
        "concepts": [row["concept_tag"] for row in concepts]
    }
def record_attempt(question_id, selected_option, is_correct):
    connection = get_db_connection()

    cursor = connection.execute("""
        INSERT INTO attempts (
            question_id,
            selected_option,
            is_correct
        )
        VALUES (?, ?, ?)
    """, (
        question_id,
        selected_option,
        int(is_correct)
    ))

    connection.commit()
    attempt_id = cursor.lastrowid
    connection.close()

    return attempt_id