import asyncio
import json
from unittest.mock import patch

import pytest
from mysql.connector import IntegrityError, errorcode

from APP.main import app
from APP.Routers import Property_Router, Room_Router, User_Router


async def request(method, path, payload=None):
    messages = []
    body = json.dumps(payload).encode() if payload is not None else b""

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        messages.append(message)

    await app(
        {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
            "method": method, "scheme": "http", "path": path,
            "raw_path": path.encode(), "query_string": b"",
            "headers": [(b"content-type", b"application/json")],
            "server": ("test", 80), "client": ("test", 1234),
        },
        receive, send,
    )
    return messages[0]["status"], json.loads(messages[1]["body"])


def test_existing_tax_id_is_rejected_before_insert():
    payload = {"name": "Ana", "phone": "123456789", "tax_id": "123456789"}
    with patch.object(User_Router, "get_user_by_tax_id", return_value={"id": 1}) as lookup, \
         patch.object(User_Router, "create_user") as create:
        status, response = asyncio.run(request("POST", "/users/", payload))
    assert status == 409
    assert response["detail"] == "A user with this tax ID already exists"
    lookup.assert_called_once_with("123456789")
    create.assert_not_called()


def test_mysql_duplicate_tax_id_is_reported_as_conflict():
    payload = {"name": "Ana", "phone": "123456789", "tax_id": "123456789"}
    error = IntegrityError(errno=errorcode.ER_DUP_ENTRY, msg="duplicate")
    with patch.object(User_Router, "get_user_by_tax_id", return_value=None), \
         patch.object(User_Router, "create_user", side_effect=error):
        status, response = asyncio.run(request("POST", "/users/", payload))
    assert status == 409
    assert response["detail"] == "A user with this tax ID already exists"


@pytest.mark.parametrize("tax_id", [None, "123456789"])
def test_new_user_creation(tax_id):
    payload = {"name": "Ana", "phone": "123456789", "tax_id": tax_id}
    with patch.object(User_Router, "get_user_by_tax_id", return_value=None) as lookup, \
         patch.object(User_Router, "create_user", return_value=7):
        status, response = asyncio.run(request("POST", "/users/", payload))
    assert status == 200
    assert response == payload | {"id": 7}
    assert lookup.call_count == (0 if tax_id is None else 1)


def test_property_with_related_records_returns_conflict():
    error = IntegrityError(errno=errorcode.ER_ROW_IS_REFERENCED_2, msg="referenced")
    with patch.object(Property_Router, "delete_property", side_effect=error):
        status, response = asyncio.run(request("DELETE", "/properties/1"))
    assert status == 409
    assert response["detail"] == "Cannot delete property while it has rooms or utility bills"


@pytest.mark.parametrize(("deleted", "expected"), [(True, 200), (False, 404)])
def test_delete_property_without_conflict(deleted, expected):
    with patch.object(Property_Router, "delete_property", return_value=deleted):
        status, _ = asyncio.run(request("DELETE", "/properties/1"))
    assert status == expected


def test_deleting_other_referenced_record_returns_conflict():
    error = IntegrityError(errno=errorcode.ER_ROW_IS_REFERENCED_2, msg="referenced")
    with patch.object(Room_Router, "delete_room", side_effect=error):
        status, response = asyncio.run(request("DELETE", "/rooms/1"))
    assert status == 409
    assert response["detail"] == "Cannot delete this record because other records depend on it"
