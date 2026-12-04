from fastapi import APIRouter, HTTPException
from pydantic import PositiveInt

from APP.Schemas.UtilBills_model import UtilityBillResponse, UtilityBillCreate
from APP.DB.Utils.properties import get_property_by_id
from APP.DB.Utils.utility_bills import (
    create_utility_bill,
    get_utility_bill_by_id,
    list_utility_bills,
    list_utility_bills_by_property,
    delete_utility_bill,
)

router = APIRouter(prefix="/bills", tags=["utility_bills"])


@router.post("/", summary="Create a new utility bill", response_model=UtilityBillResponse)
def create_utility_bill_(bill: UtilityBillCreate):
    """
    Create a new utility bill in the database.
    Validates that the referenced property exists before inserting.
    """
    if get_property_by_id(bill.property_id) is None:
        raise HTTPException(status_code=404, detail="Property not found")

    bill_data = create_utility_bill(
        bill.property_id,
        bill.type.value,
        bill.total_amount,
        bill.reference_month.isoformat(),
        return_response=True,
    )
    if bill_data is None:
        raise HTTPException(status_code=500, detail="Could not create utility bill")

    return bill_data


@router.get("/", summary="List all utility bills", response_model=list[UtilityBillResponse])
def list_utility_bills_():
    """
    List all utility bills in the database.
    """
    bills = list_utility_bills()
    return [UtilityBillResponse(**b) for b in bills]


@router.get(
    "/property/{property_id}",
    summary="List utility bills for a property",
    response_model=list[UtilityBillResponse],
)
def list_utility_bills_by_property_(property_id: PositiveInt):
    """
    List all utility bills for a given property.
    """
    bills = list_utility_bills_by_property(property_id)
    return [UtilityBillResponse(**b) for b in bills]


@router.get("/{bill_id}", summary="Get utility bill by ID", response_model=UtilityBillResponse)
def get_utility_bill(bill_id: PositiveInt):
    """
    Get a utility bill by its ID.
    """
    bill_data = get_utility_bill_by_id(bill_id)
    if bill_data is None:
        raise HTTPException(status_code=404, detail="Utility bill not found")
    return UtilityBillResponse(**bill_data)


@router.delete("/{bill_id}", summary="Delete a utility bill by ID")
def delete_utility_bill_(bill_id: PositiveInt):
    """
    Delete a utility bill by its ID.
    """
    success = delete_utility_bill(bill_id)
    if not success:
        raise HTTPException(status_code=404, detail="Utility bill not found")
    return {"message": f"Utility bill with id {bill_id} deleted successfully"}
