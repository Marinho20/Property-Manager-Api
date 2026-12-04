from fastapi import APIRouter, HTTPException
from pydantic import PositiveInt
from mysql.connector import IntegrityError, errorcode
from APP.Schemas.Property_model import PropertyResponse, createProperty
from APP.DB.Utils.properties import get_property_by_id, list_properties, delete_property, create_property

router = APIRouter(prefix="/properties", tags=["properties"])



@router.post("/", summary="Create a new property", response_model=PropertyResponse)
def create_property_(property: createProperty):
    """
    Create a new property in the database.
    """
    property_data = create_property(property.name, property.city, property.address, return_response=True)
    if property_data is None:
        raise HTTPException(status_code=500, detail="Could not create property")

    return property_data


@router.get("/", summary="List all properties", response_model=list[PropertyResponse])

def list_properties_():
    """
    List all properties in the database.
    """
    properties = list_properties()
    return [PropertyResponse(**property) for property in properties]


@router.get("/{property_id}", summary="Get a property by ID", response_model=PropertyResponse)
def get_property(property_id: PositiveInt):
    """
    Get a property by its ID.
    """
    property_data = get_property_by_id(property_id)
    if property_data is None:
        raise HTTPException(status_code=404, detail="Property not found")
    return PropertyResponse(**property_data)


@router.delete("/{property_id}", summary="Delete a property by ID")
def delete_property_(property_id: PositiveInt):
    """
    Delete a property by its ID.
    """
    try:
        success = delete_property(property_id)
    except IntegrityError as error:
        if error.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete property while it has rooms or utility bills",
            ) from error
        raise
    if not success:
        raise HTTPException(status_code=404, detail="Property not found")
    return {"message": f"Property with id {property_id} deleted successfully"}
