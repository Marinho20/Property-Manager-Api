from fastapi import APIRouter, HTTPException
from pydantic import PositiveInt

from APP.Schemas.Maintenance_model import (
    MaintenanceRequestResponse,
    MaintenanceRequestCreate,
    MaintenanceStatusUpdate,
)
from APP.DB.Utils.Users import get_user_by_id
from APP.DB.Utils.rooms import get_room_by_id
from APP.DB.Utils.maintenance_requests import (
    create_maintenance_request,
    get_maintenance_request_by_id,
    list_maintenance_requests,
    list_maintenance_requests_by_user,
    update_maintenance_request_status,
    delete_maintenance_request,
)

router = APIRouter(prefix="/maintenance", tags=["maintenance_requests"])


@router.post(
    "/", summary="Create a new maintenance request", response_model=MaintenanceRequestResponse
)
def create_maintenance_request_(request: MaintenanceRequestCreate):
    """
    Create a new maintenance request in the database.
    Validates that the user and room exist before inserting.
    """
    if get_user_by_id(request.user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    if get_room_by_id(request.room_id) is None:
        raise HTTPException(status_code=404, detail="Room not found")

    request_data = create_maintenance_request(
        request.user_id, request.room_id, request.description, request.priority.value,
        return_response=True,
    )
    if request_data is None:
        raise HTTPException(status_code=500, detail="Could not create maintenance request")

    return request_data


@router.get(
    "/", summary="List all maintenance requests", response_model=list[MaintenanceRequestResponse]
)
def list_maintenance_requests_():
    """
    List all maintenance requests in the database.
    """
    requests = list_maintenance_requests()
    return [MaintenanceRequestResponse(**r) for r in requests]


@router.get(
    "/user/{user_id}",
    summary="List maintenance requests reported by a user",
    response_model=list[MaintenanceRequestResponse],
)
def list_maintenance_requests_by_user_(user_id: PositiveInt):
    """
    List all maintenance requests reported by a given user.
    """
    requests = list_maintenance_requests_by_user(user_id)
    return [MaintenanceRequestResponse(**r) for r in requests]


@router.get(
    "/{request_id}",
    summary="Get maintenance request by ID",
    response_model=MaintenanceRequestResponse,
)
def get_maintenance_request(request_id: PositiveInt):
    """
    Get a maintenance request by its ID.
    """
    request_data = get_maintenance_request_by_id(request_id)
    if request_data is None:
        raise HTTPException(status_code=404, detail="Maintenance request not found")
    return MaintenanceRequestResponse(**request_data)


@router.patch(
    "/{request_id}/status",
    summary="Update maintenance request status",
    response_model=MaintenanceRequestResponse,
)
def update_maintenance_request_status_(request_id: PositiveInt, status_update: MaintenanceStatusUpdate):
    """
    Update the status of a maintenance request (PENDING, IN_PROGRESS, RESOLVED).
    """
    request_data = update_maintenance_request_status(request_id, status_update.status.value)
    if request_data is None:
        raise HTTPException(status_code=404, detail="Maintenance request not found")

    return MaintenanceRequestResponse(**request_data)


@router.delete("/{request_id}", summary="Delete a maintenance request by ID")
def delete_maintenance_request_(request_id: PositiveInt):
    """
    Delete a maintenance request by its ID.
    """
    success = delete_maintenance_request(request_id)
    if not success:
        raise HTTPException(status_code=404, detail="Maintenance request not found")
    return {"message": f"Maintenance request with id {request_id} deleted successfully"}
