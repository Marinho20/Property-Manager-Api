from fastapi import APIRouter, HTTPException
from pydantic import PositiveInt

from APP.Schemas.Contracts_model import ContractResponse, ContractCreate, ContractStatusUpdate
from APP.DB.Utils.Users import get_user_by_id
from APP.DB.Utils.rooms import get_room_by_id
from APP.DB.Utils.Contracts import (
    create_contract,
    get_contract_by_id,
    list_contracts,
    list_contracts_by_room,
    update_contract_status,
    delete_contract,
    room_has_active_contract
)

router = APIRouter(prefix="/contracts", tags=["contracts"])


@router.post("/", summary="Create a new contract", response_model=ContractResponse)
def create_contract_(contract: ContractCreate):
    """
    Create a new contract in the database.
    Validates that the user and room exist, and that the room does not
    already have a contract, before inserting.
    """
    if get_user_by_id(contract.user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    if get_room_by_id(contract.room_id) is None:
        raise HTTPException(status_code=404, detail="Room not found")

    if room_has_active_contract(contract.room_id):
        raise HTTPException(
            status_code=409, detail="Room already has a contract"
        )

    contract_data = create_contract(
        contract.user_id,
        contract.room_id,
        contract.start_date.isoformat(),
        contract.end_date.isoformat(),
        contract.deposit_amount,
        return_response=True,
    )
    if contract_data is None:
        raise HTTPException(status_code=500, detail="Could not create contract")

    return contract_data


@router.get("/", summary="List all contracts", response_model=list[ContractResponse])
def list_contracts_():
    """
    List all contracts in the database.
    """
    contracts = list_contracts()
    return [ContractResponse(**c) for c in contracts]


@router.get("/{contract_id}", summary="Get contract by ID", response_model=ContractResponse)
def get_contract(contract_id: PositiveInt):
    """
    Get a contract by its ID.
    """
    contract_data = get_contract_by_id(contract_id)
    if contract_data is None:
        raise HTTPException(status_code=404, detail="Contract not found")
    return ContractResponse(**contract_data)


@router.patch(
    "/{contract_id}/status", summary="Update contract status", response_model=ContractResponse
)
def update_contract_status_(contract_id: PositiveInt, status_update: ContractStatusUpdate):
    """
    Update the status of a contract (ACTIVE, TERMINATED).
    """
    if status_update.status.value == "ACTIVE":
        existing = get_contract_by_id(contract_id)
        if existing is None:
            raise HTTPException(status_code=404, detail="Contract not found")
        if existing["status"] != "ACTIVE" and room_has_active_contract(existing["room_id"]):
            raise HTTPException(status_code=409, detail="Room already has a contract")
    contract_data = update_contract_status(contract_id, status_update.status.value)
    if contract_data is None:
        raise HTTPException(status_code=404, detail="Contract not found")

    return ContractResponse(**contract_data)


@router.delete("/{contract_id}", summary="Delete a contract by ID")
def delete_contract_(contract_id: PositiveInt):
    """
    Delete a contract by its ID.
    """
    success = delete_contract(contract_id)
    if not success:
        raise HTTPException(status_code=404, detail="Contract not found")
    return {"message": f"Contract with id {contract_id} deleted successfully"}
