from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from APP.DB.Utils.create_response import create_response
from APP.Routers import Contract_Router
from APP.Schemas.Contracts_model import ContractStatusUpdate
from APP.Schemas.Property_model import PropertyResponse


def test_reactivation_rejects_another_active_contract():
    contract = {"id": 1, "room_id": 2, "status": "TERMINATED"}
    with patch.object(Contract_Router, "get_contract_by_id", return_value=contract), \
         patch.object(Contract_Router, "room_has_active_contract", return_value=True), \
         patch.object(Contract_Router, "update_contract_status") as update:
        with pytest.raises(HTTPException) as error:
            Contract_Router.update_contract_status_(1, ContractStatusUpdate(status="ACTIVE"))
    assert error.value.status_code == 409
    update.assert_not_called()


@pytest.mark.parametrize("failure", ["read", "validation"])
def test_creation_rolls_back_if_response_cannot_be_built(failure):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.lastrowid = 1
    if failure == "read":
        cursor.fetchone.side_effect = RuntimeError("read failed")
    else:
        cursor.fetchone.return_value = {"id": 1}
    with pytest.raises(Exception):
        create_response(connection, "INSERT", (), "SELECT", PropertyResponse)
    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


def test_creation_commits_after_response_validation():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.lastrowid = 1
    cursor.fetchone.return_value = {
        "id": 1, "name": "House", "city": "Lisbon", "address": "Street",
        "created_at": datetime(2026, 12, 4),
    }
    result = create_response(connection, "INSERT", (), "SELECT", PropertyResponse)
    assert result.id == 1
    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()
    connection.close.assert_called_once()
