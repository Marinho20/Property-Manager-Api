from typing import Literal

from APP.DB.Utils.connetions import get_connection


def update_status(
    table: Literal["contracts", "rooms", "maintenance_requests"], record_id: int, status: str
) -> dict | None:
    # The table identifier comes from the repository, never from a request.
    select = f"SELECT * FROM {table} WHERE id = %s FOR UPDATE"
    with get_connection() as connection:
        connection.start_transaction()
        try:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(select, (record_id,))
                record = cursor.fetchone()
                if record is not None and record["status"] != status:
                    cursor.execute(
                        f"UPDATE {table} SET status = %s WHERE id = %s", (status, record_id)
                    )
                    cursor.execute(select, (record_id,))
                    record = cursor.fetchone()
                    if record is None:
                        raise RuntimeError("Could not read the updated record")
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        return record
