import sqlite3
from unittest.mock import patch

import pytest

from APP.DB.Utils import rooms
from APP.Routers import Room_Router
from APP.Schemas.Room_model import RoomStatusUpdate


class SQLiteConnection:
    def __init__(self, database):
        self.database = database

    def cursor(self, dictionary=False):
        return SQLiteCursor(self.database.cursor())

    def close(self):
        pass


class SQLiteCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, values=()):
        self.cursor.execute(query.replace("%s", "?"), values)

    def fetchone(self):
        row = self.cursor.fetchone()
        return dict(row) if row is not None else None

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    def close(self):
        self.cursor.close()


@pytest.fixture
def database():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript("""
        CREATE TABLE rooms (
            id INTEGER PRIMARY KEY, property_id INTEGER, name TEXT, monthly_rent NUMERIC,
            has_private_bathroom INTEGER, status TEXT, created_at TEXT
        );
        CREATE TABLE contracts (id INTEGER PRIMARY KEY, room_id INTEGER, status TEXT);
        INSERT INTO rooms VALUES (1, 1, 'Room', 100, 0, 'AVAILABLE', '2026-01-01');
    """)
    with patch.object(rooms, "get_connection", side_effect=lambda: SQLiteConnection(connection)):
        yield connection
    connection.close()


def test_availability_follows_contract_lifecycle(database):
    def check(status, available):
        assert rooms.get_room_by_id(1)["status"] == status
        assert rooms.list_rooms()[0]["status"] == status
        assert bool(rooms.list_available_rooms()) is available

    check("AVAILABLE", True)
    database.execute("INSERT INTO contracts VALUES (1, 1, 'ACTIVE')")
    check("OCCUPIED", False)
    database.execute("UPDATE contracts SET status = 'TERMINATED'")
    check("AVAILABLE", True)
    database.execute("UPDATE contracts SET status = 'ACTIVE'")
    check("OCCUPIED", False)
    database.execute("DELETE FROM contracts")
    check("AVAILABLE", True)


def test_maintenance_state_is_restored_after_contract_ends(database):
    database.execute("UPDATE rooms SET status = 'MAINTENANCE'")
    database.execute("INSERT INTO contracts VALUES (1, 1, 'ACTIVE')")
    assert rooms.get_room_by_id(1)["status"] == "OCCUPIED"
    database.execute("UPDATE contracts SET status = 'TERMINATED'")
    assert rooms.get_room_by_id(1)["status"] == "MAINTENANCE"
    assert rooms.list_available_rooms() == []


def test_legacy_occupied_status_does_not_block_availability(database):
    database.execute("UPDATE rooms SET status = 'OCCUPIED'")
    assert rooms.get_room_by_id(1)["status"] == "AVAILABLE"
    assert len(rooms.list_available_rooms()) == 1


def test_manual_status_response_reports_active_contract():
    room = {
        "id": 1, "property_id": 1, "name": "Room", "monthly_rent": "100.00",
        "has_private_bathroom": False, "status": "AVAILABLE", "created_at": "2026-01-01T00:00:00",
    }
    with patch.object(Room_Router, "update_room_status", return_value=room), \
         patch.object(Room_Router, "room_has_active_contract", return_value=True):
        response = Room_Router.update_room_status_(1, RoomStatusUpdate(status="AVAILABLE"))
    assert response.status.value == "OCCUPIED"
