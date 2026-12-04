from DB.Utils import properties
from DB.Utils import utility_bills


def test_create_utility_bill():
    """
    Tests the creation of a utility bill in the real database, by first
    creating a property. After the test, deletes both the bill and the
    property from the database.
    """
    property_id = properties.create_property("test property", "test city", "test address")

    new_id = utility_bills.create_utility_bill(
        property_id, "WATER", 45.50, "2026-08-01"
    )

    try:
        bill_data = utility_bills.get_utility_bill_by_id(new_id)
        assert bill_data is not None
        assert bill_data["property_id"] == property_id
        assert bill_data["type"] == "WATER"
        assert float(bill_data["total_amount"]) == 45.50
    finally:
        utility_bills.delete_utility_bill(new_id)
        properties.delete_property(property_id)