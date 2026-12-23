import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "feedback.db"
connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

cursor.execute("""
    DELETE FROM feedback;
    DELETE FROM sqlite_sequence WHERE name = "feedback";
""")

connection.commit()
connection.close()
print("CLEARED")