# API Error Codes

This document describes the error responses currently returned by the Property Manager API. Explicit application errors use a JSON object with a `detail` field.

```json
{
  "detail": "Room not found"
}
```

The API does not currently return a separate application-specific error code. A dash in the **Internal code** column means that no such code is included in the response. The **Response detail** column contains the exact message returned by the application.

## Resource and business errors

| HTTP status | Internal code | Response detail | Description |
| --- | --- | --- | --- |
| 404 | — | `User not found` | The requested user, or the user referenced by a new contract or maintenance request, does not exist. |
| 404 | — | `Property not found` | The requested property, or the property referenced by a new room or utility bill, does not exist. |
| 404 | — | `Room not found` | The requested room, or the room referenced by a new contract or maintenance request, does not exist. |
| 404 | — | `Contract not found` | The requested contract does not exist. |
| 404 | — | `Maintenance request not found` | The requested maintenance request does not exist. |
| 404 | — | `Utility bill not found` | The requested utility bill does not exist. |
| 409 | — | `A user with this tax ID already exists` | A user with the supplied tax ID already exists. |
| 409 | — | `Room already has a contract` | A contract cannot be created or reactivated because the room already has an active contract. |
| 409 | — | `Cannot delete property while it has rooms or utility bills` | The property has dependent rooms or utility bills. |
| 409 | — | `Cannot delete this record because other records depend on it` | A database foreign key prevents deletion of a referenced record. |

## Validation and HTTP errors

| HTTP status | Internal code | Response detail | Description |
| --- | --- | --- | --- |
| 404 | — | `Not Found` | No route matches the requested path. |
| 405 | — | `Method Not Allowed` | The route does not support the requested HTTP method. |
| 422 | — | Validation error list | The request contains invalid or missing data. FastAPI returns a list in `detail`, including the location, message and validation type for each error. |

Validation errors include positive ID checks, text length limits, supported enum values, monetary limits and contract date ordering. Room status updates accept `AVAILABLE` and `MAINTENANCE`. The `OCCUPIED` status is determined by active contracts. The `type` in each validation entry is provided by Pydantic and can vary with the error. It is not a separate application-specific code.

## Server and database errors

| HTTP status | Internal code | Response detail | Description |
| --- | --- | --- | --- |
| 500 | — | `Could not create user` | User creation returned no ID. |
| 500 | — | `Could not create property` | Property creation returned no ID. |
| 500 | — | `Could not create room` | Room creation returned no ID. |
| 500 | — | `Could not create contract` | Contract creation returned no ID. |
| 500 | — | `Could not create maintenance request` | Maintenance request creation returned no ID. |
| 500 | — | `Could not create utility bill` | Utility bill creation returned no ID. |
| 500 | — | `Database integrity error` | A database integrity error occurred that is not handled as a specific conflict. |
| 500 | — | `Internal Server Error` | An unhandled server error occurred. The default response is plain text. |
| 503 | — | `Database unavailable` | The application could not open a database connection. |
