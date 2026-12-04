from DB.Utils import Users

def test_create_user():
    """
    Tests the creatin of a user in the real database, after the tests automaticly deletes the user from the database.
    """

    new_id = Users.create_user("test_user", "1234567890", "123456789")

    try:
        user_data = Users.get_user_by_id(new_id)
        assert user_data is not None
        assert user_data["name"] == "test_user"
        assert user_data["phone"] == "1234567890"
        assert user_data["tax_id"] == "123456789"
    finally:
        Users.delete_user(new_id)

