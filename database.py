import sqlite3
from datetime import datetime


DB_NAME = "honeypot.db"


def create_database():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS login_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_ip TEXT NOT NULL,
            username TEXT NOT NULL,
              timestamp TEXT NOT NULL,
            result TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

def save_attempt(client_ip, username):

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        """
        INSERT INTO login_attempts
        (client_ip, username, timestamp, result)
        VALUES (?, ?, ?, ?)
        """,
        (client_ip, username, timestamp, "FAILED")
    )

    connection.commit()
    connection.close()