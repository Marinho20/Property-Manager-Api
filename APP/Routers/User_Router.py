from fastapi import APIRouter, FastAPI, HTTPException
from pydantic import PositiveInt
from mysql.connector import IntegrityError, errorcode
from APP.Schemas.User_model import UserResponse, UserCreate
from APP.DB.Utils.Users import get_user_by_id, get_user_by_tax_id, list_users, delete_user, create_user

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", summary="Create a new user", response_model=UserResponse)

def create_user_(user: UserCreate):
    """
    Create a new user in the database.
    """
    if user.tax_id is not None and get_user_by_tax_id(user.tax_id) is not None:
        raise HTTPException(status_code=409, detail="A user with this tax ID already exists")

    try:
        user_id = create_user(user.name, user.phone, user.tax_id)
    except IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY and user.tax_id is not None:
            raise HTTPException(
                status_code=409, detail="A user with this tax ID already exists"
            ) from error
        raise
    if user_id is None:
        raise HTTPException(status_code=500, detail="Could not create user")
    
    return UserResponse(id=user_id, **user.model_dump())


@router.get("/{user_id}", summary="Get user by ID", response_model=UserResponse)

def get_user(user_id: PositiveInt):
    """
    Get a user by their ID.
    """
    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(**user)


@router.get("/", summary="List all users", response_model=list[UserResponse])
def list_users_():
    """
    List all users in the database.
    """
    users = list_users()
    return [UserResponse(**user) for user in users]


@router.delete("/{user_id}", summary="Delete a user by ID")
def delete_user_(user_id: PositiveInt):
    """
    Delete a user by their ID.
    """
    deleted = delete_user(user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")   

    return {"message": f"User with id {user_id} deleted successfully."}
