from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from mysql.connector import IntegrityError, errorcode

from APP.DB.Utils.connetions import DatabaseUnavailable
from APP.Routers.Property_Router import router as Property_Router
from APP.Routers.User_Router import router as users_router
from APP.Routers.Room_Router import router as rooms_router
from APP.Routers.Contract_Router import router as contracts_router
from APP.Routers.UtilBills_Router import router as utility_bills_router
from APP.Routers.Maintenance_Router import router as maintenance_router


app = FastAPI(
    title="Property Manager API",
    description="API para gestão de propriedades e utilizadores",
    version="1.0.0"
)


@app.exception_handler(DatabaseUnavailable)
async def handle_database_unavailable(_request: Request, _error: DatabaseUnavailable):
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.exception_handler(IntegrityError)
async def handle_integrity_error(_request: Request, error: IntegrityError):
    if error.errno == errorcode.ER_ROW_IS_REFERENCED_2:
        return JSONResponse(
            status_code=409,
            content={"detail": "Cannot delete this record because other records depend on it"},
        )
    return JSONResponse(status_code=500, content={"detail": "Database integrity error"})


app.include_router(users_router)
app.include_router(Property_Router)
app.include_router(rooms_router)
app.include_router(contracts_router)
app.include_router(utility_bills_router)
app.include_router(maintenance_router)

@app.get("/", summary="Welcome endpoint", tags=["root"])
def root():
    return {"message": "Welcome to the Property Manager API!"}
