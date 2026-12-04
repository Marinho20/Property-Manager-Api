from DB.Utils import properties
from DB.Utils import rooms
from DB.Utils import Users
from DB.Utils import Contracts


def test_create_contract():
    """
    Tests the creation of a contract in the real database. Sets up a
    property, a room and a user first, since a contract depends on both.
    After the test, deletes everything created, in the correct order
    (contract first, then room and user, then property last), to avoid
    foreign key errors.
    """
    property_id = properties.create_property("test property", "test city", "test address")
    room_id = rooms.create_room(property_id, "test_room", 500.0)
    user_id = Users.create_user("test_user", "912345678", "123456789")

    new_id = Contracts.create_contract(
        user_id, room_id, "2026-09-01", "2027-07-31", 500.0
    )

    try:
        contract_data = Contracts.get_contract_by_id(new_id)
        assert contract_data is not None
        assert contract_data["user_id"] == user_id
        assert contract_data["room_id"] == room_id
        assert float(contract_data["deposit_amount"]) == 500.0
        assert contract_data["status"] == "ACTIVE"
    finally:
        Contracts.delete_contract(new_id)
        rooms.delete_room(room_id)
        Users.delete_user(user_id)
        properties.delete_property(property_id)