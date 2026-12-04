from APP.DB.Utils.connetions import get_connection
from APP.DB.Utils.create_response import create_response
from APP.Schemas.Property_model import PropertyResponse


def create_property(name: str, city: str, address: str, *, return_response: bool = False) -> int | PropertyResponse | None:
    """
    Inserts a new property into the database and returns the generated id.
    Returns None if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    query = "INSERT INTO properties (name, city, address) VALUES (%s, %s, %s)"
    values = (name, city, address)
    if return_response:
        return create_response(connection, query, values, 'SELECT * FROM properties WHERE id = %s', PropertyResponse)

    cursor = connection.cursor()
    try:
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


def get_property_by_id(property_id: int) -> dict | None:
    """
    Fetches a property by id. Returns None if it doesn't exist,
    or if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM properties WHERE id = %s"
        cursor.execute(query, (property_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def list_properties() -> list[dict]:
    """
    Fetches all properties. Returns an empty list if the connection
    could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM properties")
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def delete_property(property_id: int) -> bool:
    """
    Deletes a property by id. Returns True if a row was deleted, False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM properties WHERE id = %s", (property_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()