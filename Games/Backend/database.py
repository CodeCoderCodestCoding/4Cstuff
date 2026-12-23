import os
import psycopg

def get_connection():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not present.")
    return psycopg.connect(database_url)

def initialise_database():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback (
                    id BIGSERIAL PRIMARY KEY,
                    game TEXT NOT NULL,
                    message TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    reviewed BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)

def save_feedback(game, message, classification):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO feedback (game, message, classification)
                VALUES (%s, %s, %s)
            """, (game, message, classification))

def record_download(game, visitor_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO downloads (game, visitor_id)
                VALUES (%s, %s)
                ON CONFLICT (game, visitor_id) DO NOTHING
            """, (game, visitor_id))

def get_download_count(game):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM downloads
                WHERE game = %s
            """, (game,))

            result = cursor.fetchone()

            if result is None:
                return 0
            return result[0]