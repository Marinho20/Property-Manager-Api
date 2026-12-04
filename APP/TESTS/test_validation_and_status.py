from datetime import datetime
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from APP.Routers import Contract_Router, Maintenance_Router, Room_Router
from APP.Schemas.Contracts_model import ContractCreate, ContractResponse, ContractStatusUpdate
from APP.Schemas.Maintenance_model import MaintenanceRequestCreate, MaintenanceStatusUpdate
from APP.Schemas.Property_model import createProperty
from APP.Schemas.Room_model import RoomCreate, RoomStatusUpdate
from APP.Schemas.User_model import UserCreate
from APP.Schemas.UtilBills_model import UtilityBillCreate


CONTRACT = {
    "user_id": 1, "room_id": 2, "start_date": "2026-12-01",
    "end_date": "2027-01-01", "deposit_amount": "125.50",
}


@pytest.mark.parametrize(
    ("model", "field", "payload"),
    [
        (ContractCreate, "deposit_amount", CONTRACT),
        (RoomCreate, "monthly_rent", {"property_id": 1, "name": "Room"}),
        (
            UtilityBillCreate, "total_amount",
            {"property_id": 1, "type": "WATER", "reference_month": "2026-12-01"},
        ),
    ],
)
def test_money_limits(model, field, payload):
    for amount in ("0", "999999.99", "125.50"):
        result = model(**(payload | {field: amount}))
        assert isinstance(getattr(result, field), Decimal)
        assert getattr(result, field) == Decimal(amount)

    for amount in ("-0.01", "1000000.00", "1.001", "NaN", "Infinity"):
        with pytest.raises(ValidationError):
            model(**(payload | {field: amount}))


@pytest.mark.parametrize("end_date", ["2026-12-01", "2026-11-30"])
def test_contract_end_must_be_after_start(end_date):
    with pytest.raises(ValidationError, match="end_date must be after start_date"):
        ContractCreate(**(CONTRACT | {"end_date": end_date}))


def test_legacy_contract_can_still_be_serialized():
    response = ContractResponse(
        **(CONTRACT | {"end_date": "2026-11-30"}), id=1,
        status="TERMINATED", created_at=datetime(2026, 12, 1),
    )
    assert response.model_dump(mode="json")["deposit_amount"] == "125.50"


@pytest.mark.parametrize(
    ("model", "payload"),
    [
        (RoomCreate, {"property_id": 0, "name": "Room", "monthly_rent": "0"}),
        (RoomCreate, {"property_id": 1, "name": "a" * 51, "monthly_rent": "0"}),
        (UserCreate, {"name": "User", "phone": "1" * 21}),
        (createProperty, {"name": "Property", "city": "a" * 101, "address": "Street"}),
        (MaintenanceRequestCreate, {"user_id": 1, "room_id": 2, "description": "\u00e1" * 32_768}),
    ],
)
def test_input_limits(model, payload):
    with pytest.raises(ValidationError):
        model(**payload)


@pytest.mark.parametrize(
    ("update", "schema", "table", "record", "requested"),
    [
        (
            Contract_Router.update_contract_status_, ContractStatusUpdate, "contracts",
            CONTRACT | {"status": "ACTIVE"}, "TERMINATED",
        ),
        (
            Room_Router.update_room_status_, RoomStatusUpdate, "rooms",
            {"property_id": 1, "name": "Room", "monthly_rent": "0", "status": "AVAILABLE"},
            "MAINTENANCE",
        ),
        (
            Maintenance_Router.update_maintenance_request_status_, MaintenanceStatusUpdate,
            "maintenance_requests",
            {"user_id": 1, "room_id": 2, "description": "Leak", "status": "PENDING"},
            "RESOLVED",
        ),
    ],
)
@pytest.mark.parametrize("outcome", ["changed", "unchanged", "missing"])
def test_patch_status(update, schema, table, record, requested, outcome):
    before = record | {"id": 1, "created_at": datetime(2026, 12, 1)}
    after = before | {"status": requested}
    rows = {"changed": [before, after], "unchanged": [after], "missing": [None]}
    connection = MagicMock()
    connection.__enter__.return_value = connection
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = rows[outcome]

    with patch("APP.DB.Utils.status.get_connection", return_value=connection) as connect, \
         patch("APP.Routers.Room_Router.room_has_active_contract", return_value=False):
        if outcome == "missing":
            with pytest.raises(HTTPException) as error:
                update(1, schema(status=requested))
            assert error.value.status_code == 404
        else:
            assert update(1, schema(status=requested)).status.value == requested

    connect.assert_called_once_with()
    connection.start_transaction.assert_called_once_with()
    connection.commit.assert_called_once_with()
    statements = [call.args[0] for call in cursor.execute.call_args_list]
    select = f"SELECT * FROM {table} WHERE id = %s FOR UPDATE"
    expected = [select, f"UPDATE {table} SET status = %s WHERE id = %s", select]
    assert statements == (expected if outcome == "changed" else [select])


def test_status_update_rolls_back_if_read_fails():
    connection = MagicMock()
    connection.__enter__.return_value = connection
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [{"status": "AVAILABLE"}, RuntimeError("Read failed")]

    with patch("APP.DB.Utils.status.get_connection", return_value=connection):
        with pytest.raises(RuntimeError, match="Read failed"):
            Room_Router.update_room_status_(1, RoomStatusUpdate(status="MAINTENANCE"))

    connection.rollback.assert_called_once_with()
    connection.commit.assert_not_called()
