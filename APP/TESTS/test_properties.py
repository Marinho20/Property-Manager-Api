from DB.Utils import properties

def test_creation():
    """
    creates a test property and checks if it was created successfully by retrieving it from the database
    in the end it deletes the test property from the database
    """

    new_id = properties.create_property("test property","test city", "test address")

    try:
        property_data = properties.get_property_by_id(new_id)
        assert property_data is not None
        assert property_data["name"] == "test property"
        assert property_data["city"] == "test city"
        assert property_data["address"] == "test address"
        
    finally:
        properties.delete_property(new_id)
        