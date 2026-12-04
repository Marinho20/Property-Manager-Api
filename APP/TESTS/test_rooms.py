from DB.Utils import rooms
from DB.Utils import properties


def test_create_room():
    """
    Tests the creation of a room by creating a property and then creating
    a room for that property. After the test, deletes the room and the
    property from the database.
    """
    property_id = properties.create_property("test property", "test city", "test address")
    # already tested, no need to test property creation again
    new_id = rooms.create_room(property_id, "test_room", 1000.0)

    try:
        room_data = rooms.get_room_by_id(new_id)
        assert room_data is not None
        assert room_data["name"] == "test_room"
        assert room_data["monthly_rent"] == 1000.0
        assert room_data["property_id"] == property_id
    finally:
        rooms.delete_room(new_id)
        properties.delete_property(property_id)