from decimal import Decimal

from APP.DB.Utils.connetions import get_connection
from APP.DB.Utils.create_response import create_response
from APP.Schemas.UtilBills_model import UtilityBillResponse


def create_utility_bill(
    property_id: int, bill_type: str, total_amount: Decimal, reference_month: str,
    *, return_response: bool = False,
) -> int | UtilityBillResponse | None:
    """
    Inserts a new utility bill into the database and returns the generated id.
    Returns None if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    query = """
        INSERT INTO utility_bills (property_id, type, total_amount, reference_month)
        VALUES (%s, %s, %s, %s)
    """
    values = (property_id, bill_type, total_amount, reference_month)
    if return_response:
        return create_response(connection, query, values, 'SELECT * FROM utility_bills WHERE id = %s', UtilityBillResponse)

    cursor = connection.cursor()
    try:
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


def get_utility_bill_by_id(bill_id: int) -> dict | None:
    """
    Fetches a utility bill by id. Returns None if it doesn't exist,
    or if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM utility_bills WHERE id = %s"
        cursor.execute(query, (bill_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def list_utility_bills() -> list[dict]:
    """
    Fetches all utility bills. Returns an empty list if the connection
    could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM utility_bills")
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def list_utility_bills_by_property(property_id: int) -> list[dict]:
    """
    Fetches all utility bills for a given property. Useful to answer
    "how much does this house owe this month" style queries.
    Returns an empty list if the connection could not be opened.
    """
    connection = get_connection()
    if connection is None:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        query = "SELECT * FROM utility_bills WHERE property_id = %s"
        cursor.execute(query, (property_id,))
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def delete_utility_bill(bill_id: int) -> bool:
    """
    Deletes a utility bill by id. Returns True if a row was deleted, False otherwise.
    """
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM utility_bills WHERE id = %s", (bill_id,))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()