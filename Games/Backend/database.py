import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "feedback.db"

def initialise_database():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game TEXT NOT NULL,
            message TEXT NOT NULL,
            classification TEXT NOT NULL,
            reviewed BOOLEAN NOT NULL DEFAULT 0
        )
    """)

    connection.commit()
    connection.close()

def save_feedback(game, message, classification):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO feedback(game, message, classification)
        VALUES (?, ?, ?)
    """,
    (game, message, classification)
    )

    connection.commit()
    connection.close()

if __name__ == "__main__":
    initialise_database()