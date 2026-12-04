from APP.DB.Utils.connetions import get_connection


def get_user_by_tax_id(tax_id: str) -> dict | None:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE tax_id = %s", (tax_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def create_user(name: str, phone: str, tax_id: str | None = None) -> int | None:
    """
    Inserts a new user into the database and returns the generated id.
    Returns None if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor()
    try:
        query = "INSERT INTO users (name, phone, tax_id) VALUES (%s, %s, %s)"
        values = (name, phone, tax_id)
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


def get_user_by_id(user_id: int) -> dict | None:
    """
    Fetches a user by id. Returns None if it doesn't exist,
    or if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM users WHERE id = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def list_users() -> list[dict]:
    """
    Fetches all users. Returns an empty list if the connection could
    not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users")
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def delete_user(user_id: int) -> bool:
    """
    Deletes a user by id. Returns True if a row was deleted, False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()
