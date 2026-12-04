from decimal import Decimal

from APP.DB.Utils.connetions import get_connection
from APP.DB.Utils.create_response import create_response
from APP.Schemas.Room_model import RoomResponse
from APP.DB.Utils.status import update_status


ROOM_SELECT = """
    SELECT rooms.id, rooms.property_id, rooms.name, rooms.monthly_rent,
           rooms.has_private_bathroom,
           CASE WHEN EXISTS (
               SELECT 1 FROM contracts
               WHERE contracts.room_id = rooms.id AND contracts.status = 'ACTIVE'
           ) THEN 'OCCUPIED'
             WHEN rooms.status = 'OCCUPIED' THEN 'AVAILABLE'
             ELSE rooms.status END AS status,
           rooms.created_at
    FROM rooms
"""


def create_room(
    property_id: int, name: str, monthly_rent: Decimal, has_private_bathroom: bool = False,
    *, return_response: bool = False,
) -> int | RoomResponse | None:
    """
    Inserts a new room into the database and returns the generated id.
    Returns None if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    query = """
        INSERT INTO rooms (property_id, name, monthly_rent, has_private_bathroom)
        VALUES (%s, %s, %s, %s)
    """
    values = (property_id, name, monthly_rent, has_private_bathroom)
    if return_response:
        return create_response(connection, query, values, ROOM_SELECT + ' WHERE rooms.id = %s', RoomResponse)

    cursor = connection.cursor()
    try:
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


def get_room_by_id(room_id: int) -> dict | None:
    """
    Fetches a room by id. Returns None if it doesn't exist,
    or if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)
    try:
        query = ROOM_SELECT + " WHERE rooms.id = %s"
        cursor.execute(query, (room_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def list_rooms() -> list[dict]:
    """
    Fetches all rooms. Returns an empty list if the connection
    could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(ROOM_SELECT)
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def list_available_rooms() -> list[dict]:
    """
    Fetches all rooms with status AVAILABLE. Returns an empty list if
    the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(ROOM_SELECT + """
            WHERE rooms.status IN ('AVAILABLE', 'OCCUPIED')
              AND NOT EXISTS (
                  SELECT 1 FROM contracts
                  WHERE contracts.room_id = rooms.id AND contracts.status = 'ACTIVE'
              )
        """)
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def update_room_status(room_id: int, status: str) -> dict | None:
    return update_status("rooms", room_id, status)


def delete_room(room_id: int) -> bool:
    """
    Deletes a room by id. Returns True if a row was deleted, False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM rooms WHERE id = %s", (room_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()
