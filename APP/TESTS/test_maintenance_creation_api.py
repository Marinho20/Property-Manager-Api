import asyncio
import json
from datetime import datetime
from unittest.mock import patch

from APP.main import app
from APP.Routers import Maintenance_Router


async def post_maintenance(payload):
    messages = []
    received = False

    async def receive():
        nonlocal received
        if not received:
            received = True
            return {"type": "http.request", "body": json.dumps(payload).encode(), "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        messages.append(message)

    await app(
        {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
            "method": "POST", "scheme": "http", "path": "/maintenance/",
            "raw_path": b"/maintenance/", "query_string": b"",
            "headers": [(b"content-type", b"application/json")],
            "server": ("test", 80), "client": ("test", 1234),
        },
        receive,
        send,
    )
    return messages[0]["status"], json.loads(messages[1]["body"])


def test_create_maintenance_returns_saved_request():
    payload = {"user_id": 1, "room_id": 2, "description": "Leaking tap", "priority": "HIGH"}
    saved = payload | {"id": 3, "status": "PENDING", "created_at": datetime(2026, 12, 4)}
    with patch.object(Maintenance_Router, "get_user_by_id", return_value={"id": 1}), \
         patch.object(Maintenance_Router, "get_room_by_id", return_value={"id": 2}), \
         patch.object(Maintenance_Router, "create_maintenance_request", return_value=Maintenance_Router.MaintenanceRequestResponse(**saved)) as create, \
         patch.object(Maintenance_Router, "get_maintenance_request_by_id", return_value=saved) as get:
        status, response = asyncio.run(post_maintenance(payload))

    assert status == 200
    assert response == payload | {"id": 3, "status": "PENDING", "created_at": "2026-12-04T00:00:00"}
    create.assert_called_once_with(1, 2, "Leaking tap", "HIGH", return_response=True)
    get.assert_not_called()


def test_create_maintenance_reports_missing_saved_request():
    payload = {"user_id": 1, "room_id": 2, "description": "Leaking tap"}
    with patch.object(Maintenance_Router, "get_user_by_id", return_value={"id": 1}), \
         patch.object(Maintenance_Router, "get_room_by_id", return_value={"id": 2}), \
         patch.object(Maintenance_Router, "create_maintenance_request", return_value=None), \
         patch.object(Maintenance_Router, "get_maintenance_request_by_id", return_value=None):
        status, response = asyncio.run(post_maintenance(payload))

    assert status == 500
    assert response == {"detail": "Could not create maintenance request"}
