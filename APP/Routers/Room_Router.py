from fastapi import APIRouter, HTTPException
from pydantic import PositiveInt

from APP.Schemas.Room_model import RoomResponse, RoomCreate, RoomStatusUpdate
from APP.DB.Utils.properties import get_property_by_id
from APP.DB.Utils.Contracts import room_has_active_contract
from APP.DB.Utils.rooms import (
    create_room,
    get_room_by_id,
    list_rooms,
    list_available_rooms,
    update_room_status,
    delete_room,
)

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.post("/", summary="Create a new room", response_model=RoomResponse)
def create_room_(room: RoomCreate):
    """
    Create a new room in the database.
    Checks that the referenced property exists before inserting, so a bad
    property_id returns a clear 404 instead of a raw database error.
    """
    property_data = get_property_by_id(room.property_id)
    if property_data is None:
        raise HTTPException(status_code=404, detail="Property not found")

    room_data = create_room(
        room.property_id, room.name, room.monthly_rent, room.has_private_bathroom,
        return_response=True,
    )
    if room_data is None:
        raise HTTPException(status_code=500, detail="Could not create room")

    return room_data


@router.get("/", summary="List all rooms", response_model=list[RoomResponse])
def list_rooms_():
    """
    List all rooms in the database.
    """
    rooms = list_rooms()
    return [RoomResponse(**r) for r in rooms]


@router.get("/available", summary="List available rooms", response_model=list[RoomResponse])
def list_available_rooms_():
    """
    List all rooms with status AVAILABLE.
    """
    rooms = list_available_rooms()
    return [RoomResponse(**r) for r in rooms]


@router.get("/{room_id}", summary="Get room by ID", response_model=RoomResponse)
def get_room(room_id: PositiveInt):
    """
    Get a room by its ID.
    """
    room_data = get_room_by_id(room_id)
    if room_data is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return RoomResponse(**room_data)


@router.patch("/{room_id}/status", summary="Update room status", response_model=RoomResponse)
def update_room_status_(room_id: PositiveInt, status_update: RoomStatusUpdate):
    """
    Update the manual status of a room (AVAILABLE or MAINTENANCE).
    """
    room_data = update_room_status(room_id, status_update.status.value)
    if room_data is None:
        raise HTTPException(status_code=404, detail="Room not found")

    if room_has_active_contract(room_id):
        room_data["status"] = "OCCUPIED"
    return RoomResponse(**room_data)


@router.delete("/{room_id}", summary="Delete a room by ID")
def delete_room_(room_id: PositiveInt):
    """
    Delete a room by its ID.
    """
    success = delete_room(room_id)
    if not success:
        raise HTTPException(status_code=404, detail="Room not found")
    return {"message": f"Room with id {room_id} deleted successfully"}
