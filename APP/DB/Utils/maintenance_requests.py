from APP.DB.Utils.connetions import get_connection
from APP.DB.Utils.create_response import create_response
from APP.Schemas.Maintenance_model import MaintenanceRequestResponse
from APP.DB.Utils.status import update_status


def create_maintenance_request(
    user_id: int, room_id: int, description: str, priority: str = "LOW",
    *, return_response: bool = False,
) -> int | MaintenanceRequestResponse | None:
    """
    Inserts a new maintenance request into the database and returns the
    generated id. Returns None if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    query = """
        INSERT INTO maintenance_requests (user_id, room_id, description, priority)
        VALUES (%s, %s, %s, %s)
    """
    values = (user_id, room_id, description, priority)
    if return_response:
        return create_response(connection, query, values, 'SELECT * FROM maintenance_requests WHERE id = %s', MaintenanceRequestResponse)

    cursor = connection.cursor()
    try:
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


def get_maintenance_request_by_id(request_id: int) -> dict | None:
    """
    Fetches a maintenance request by id. Returns None if it doesn't exist,
    or if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM maintenance_requests WHERE id = %s"
        cursor.execute(query, (request_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def list_maintenance_requests() -> list[dict]:
    """
    Fetches all maintenance requests. Returns an empty list if the
    connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM maintenance_requests")
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def list_maintenance_requests_by_user(user_id: int) -> list[dict]:
    """
    Fetches all maintenance requests reported by a given user. Useful
    for a tenant to see their own reported requests.
    Returns an empty list if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM maintenance_requests WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def update_maintenance_request_status(request_id: int, status: str) -> dict | None:
    return update_status("maintenance_requests", request_id, status)


def delete_maintenance_request(request_id: int) -> bool:
    """
    Deletes a maintenance request by id. Returns True if a row was deleted,
    False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM maintenance_requests WHERE id = %s", (request_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()