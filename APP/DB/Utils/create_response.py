def create_response(connection, query, values, select_query, response_model):
    """Insert, read and validate the response before committing the transaction."""
    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(query, values)
            record_id = cursor.lastrowid
            cursor.execute(select_query, (record_id,))
            record = cursor.fetchone()
            if record is None:
                raise RuntimeError("Could not retrieve the created record")
            response = response_model(**record)
        connection.commit()
        return response
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
