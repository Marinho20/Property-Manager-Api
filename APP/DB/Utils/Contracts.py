from decimal import Decimal

from APP.DB.Utils.connetions import get_connection
from APP.DB.Utils.create_response import create_response
from APP.Schemas.Contracts_model import ContractResponse
from APP.DB.Utils.status import update_status


def create_contract(
    user_id: int, room_id: int, start_date: str, end_date: str, deposit_amount: Decimal,
    *, return_response: bool = False,
) -> int | ContractResponse | None:
    """
    Inserts a new contract into the database and returns the generated id.
    Returns None if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    query = """
        INSERT INTO contracts (user_id, room_id, start_date, end_date, deposit_amount)
        VALUES (%s, %s, %s, %s, %s)
    """
    values = (user_id, room_id, start_date, end_date, deposit_amount)
    if return_response:
        return create_response(connection, query, values, 'SELECT * FROM contracts WHERE id = %s', ContractResponse)

    cursor = connection.cursor()
    try:
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


def get_contract_by_id(contract_id: int) -> dict | None:
    """
    Fetches a contract by id. Returns None if it doesn't exist,
    or if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM contracts WHERE id = %s"
        cursor.execute(query, (contract_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def list_contracts() -> list[dict]:
    """
    Fetches all contracts. Returns an empty list if the connection
    could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM contracts")
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def list_contracts_by_room(room_id: int) -> list[dict]:
    """
    Fetches all contracts for a given room. Useful to check whether a
    room already has an ACTIVE contract before creating a new one.
    Returns an empty list if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM contracts WHERE room_id = %s"
        cursor.execute(query, (room_id,))
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def update_contract_status(contract_id: int, status: str) -> dict | None:
    return update_status("contracts", contract_id, status)


def delete_contract(contract_id: int) -> bool:
    """
    Deletes a contract by id. Returns True if a row was deleted, False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM contracts WHERE id = %s", (contract_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()


def room_has_active_contract(room_id: int) -> bool:
    """
    Checks if a room has an ACTIVE contract.
    Returns True if it does, False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        query = "SELECT COUNT(*) FROM contracts WHERE room_id = %s AND status = 'ACTIVE'"
        cursor.execute(query, (room_id,))
        count = cursor.fetchone()[0]
        return count > 0
    finally:
        cursor.close()
        connection.close()