from DB.Utils import properties
from DB.Utils import rooms
from DB.Utils import Users
from DB.Utils import maintenance_requests


def test_create_maintenance_request():
    """
    Tests the creation of a maintenance request in the real database.
    Sets up a property, a room and a user first, since a request depends
    on both. After the test, deletes everything created, in the correct
    order to avoid foreign key errors.
    """
    property_id = properties.create_property("test property", "test city", "test address")
    room_id = rooms.create_room(property_id, "test_room", 500.0)
    user_id = Users.create_user("test_user", "912345678", "123456789")

    new_id = maintenance_requests.create_maintenance_request(
        user_id, room_id, "Leaking tap", "HIGH"
    )

    try:
        request_data = maintenance_requests.get_maintenance_request_by_id(new_id)
        assert request_data is not None
        assert request_data["user_id"] == user_id
        assert request_data["room_id"] == room_id
        assert request_data["description"] == "Leaking tap"
        assert request_data["priority"] == "HIGH"
        assert request_data["status"] == "PENDING"
    finally:
        maintenance_requests.delete_maintenance_request(new_id)
        rooms.delete_room(room_id)
        Users.delete_user(user_id)
        properties.delete_property(property_id)