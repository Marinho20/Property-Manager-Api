import os

import mysql.connector
from dotenv import load_dotenv

#Load environment variables from .env file 
load_dotenv()


class DatabaseUnavailable(RuntimeError):
    """The application could not open a database connection."""


def get_connection():
    """Open a MySQL connection that the caller must close."""
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
        )
    except mysql.connector.Error as error:
        raise DatabaseUnavailable("Database unavailable") from error


if __name__ == "__main__":
    conn = get_connection()
    print("Connected to the database")
    conn.close()
