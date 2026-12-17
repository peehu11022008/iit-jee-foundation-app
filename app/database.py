
import sqlite3
from pathlib import Path

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DATABASE_PATH = BASE_DIR / "questions.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    # Return database rows like dictionaries
    connection.row_factory = sqlite3.Row

    return connection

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


def init_db():
    create_questions_table()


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


def get_all_questions():
    connection = get_db_connection()

    questions = connection.execute(
        "SELECT * FROM questions ORDER BY id"
    ).fetchall()

    connection.close()

    return questions
