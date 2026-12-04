# UniStay Engine

A backend REST API for managing student housing, including users, properties, rooms, contracts, utility bills, and maintenance requests. Built as a solo learning project to practice raw SQL data access, request validation, automated testing, and a layered architecture.

The API is intended for a single-user application and currently has no authentication or frontend.

## Tech Stack

- **Language and framework:** Python 3.12 and FastAPI
- **Database:** MySQL, accessed through `mysql-connector-python`
- **Validation:** Pydantic request and response models
- **Testing:** pytest, with simulated dependencies, an in-memory SQLite fixture, and basic MySQL integration tests
- **Configuration:** environment variables loaded through `python-dotenv`

## Why no ORM?

This project intentionally uses raw SQL instead of SQLAlchemy or SQLModel. The goal is to learn how a Python application interacts with a database, including connection handling, cursors, transactions, and SQL queries.

## Architecture

```text
APP/
├── main.py                     # FastAPI app and exception handlers
├── DB/
│   ├── Tables/                 # SQL scripts for a new database
│   ├── Migrations/             # SQL changes for existing databases
│   └── Utils/                  # Connections, SQL queries and transactions
│       ├── connetions.py
│       ├── Users.py
│       ├── properties.py
│       ├── rooms.py
│       ├── Contracts.py
│       ├── utility_bills.py
│       ├── maintenance_requests.py
│       ├── create_response.py
│       └── status.py
├── Schemas/                    # Pydantic request and response models
├── Routers/                    # FastAPI endpoints for each entity
├── TESTS/                      # pytest tests
└── Docs/
    └── ERROR_CODES.md          # API error responses
```

**Key design decisions**

- **Database connections:** data-access operations open and close MySQL connections. Connection failures are reported by the API as `503 Service Unavailable`.
- **Validation:** Pydantic validates request data, including positive IDs, text lengths, monetary amounts, and contract date ordering. Monetary values use `Decimal` and are returned as JSON strings.
- **References and conflicts:** creation endpoints check referenced records. Duplicate tax IDs, active-contract conflicts, and deletion of referenced records return `409 Conflict`.
- **Transactions:** property, room, contract, utility bill, and maintenance request creation reads and validates the response before committing. Status updates also run in a transaction.
- **Room availability:** an active contract makes a room `OCCUPIED`. Manual room status updates accept `AVAILABLE` or `MAINTENANCE`. The contract status is managed manually and does not change automatically based on its dates.

## Data Model

| Table | Description |
| --- | --- |
| `users` | Name, phone, and optional unique tax ID |
| `properties` | Name, city, and address |
| `rooms` | Belongs to a property, with rent, private bathroom, and status (`AVAILABLE`, `OCCUPIED`, or `MAINTENANCE`) |
| `contracts` | Links a user to a room, with start and end dates, deposit, and status (`ACTIVE` or `TERMINATED`) |
| `utility_bills` | Belongs to a property, with type (`WATER`, `ELECTRICITY`, `GAS`, or `INTERNET`), amount, and reference month |
| `maintenance_requests` | Reported by a user for a room, with status (`PENDING`, `IN_PROGRESS`, or `RESOLVED`) and priority (`LOW` or `HIGH`) |

## Getting Started

### 1. Clone and install dependencies

```bash
git clone <repo-url>
cd Property_Manager
pip install -r requeriments.txt
```

### 2. Set up the database

Create a MySQL database and select it in your MySQL client. For a new database, run the scripts in `APP/DB/Tables/` in this order to satisfy the foreign keys.

1. `create_users.sql`
2. `create_properties.sql`
3. `create_rooms.sql`
4. `create_contracts.sql`
5. `create_utility_bills.sql`
6. `create_maintenance_requests.sql`

For an existing database created with the older Portuguese column names, inspect each affected table and use the relevant `ALTER TABLE` statements in `APP/DB/Migrations/001_align_user_and_property_columns.sql`. The migration requires MySQL 8.0 or later and is intended for tables that still use the original names.

### 3. Configure environment variables

Create a `.env` file in the project root and use the database name selected above.

```dotenv
DB_HOST=127.0.0.1
DB_USER=your_database_user
DB_PASSWORD=your_password_here
DB_NAME=unistay
```

### 4. Run the API

```bash
uvicorn APP.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

### 5. Run the tests

Run the tests that use simulated dependencies and an in-memory SQLite fixture from the project root.

```bash
python -m pytest -v APP/TESTS/test_contract_and_creation_transactions.py APP/TESTS/test_database_conflicts.py APP/TESTS/test_maintenance_creation_api.py APP/TESTS/test_room_availability.py APP/TESTS/test_validation_and_status.py
```

The six basic entity tests use the MySQL database configured in `.env`. They create and delete records, so configure a separate test database before running them. Their `DB.Utils` imports require the `APP` directory on `PYTHONPATH` in addition to the project root. For example, in PowerShell from the project root.

```powershell
$env:PYTHONPATH = "$PWD\APP"
python -m pytest -v APP/TESTS
```

## API Overview

- `POST /users/`, `GET /users/`, `GET /users/{id}`, `DELETE /users/{id}`
- `POST /properties/`, `GET /properties/`, `GET /properties/{id}`, `DELETE /properties/{id}`
- `POST /rooms/`, `GET /rooms/`, `GET /rooms/available`, `GET /rooms/{id}`, `PATCH /rooms/{id}/status`, `DELETE /rooms/{id}`
- `POST /contracts/`, `GET /contracts/`, `GET /contracts/{id}`, `PATCH /contracts/{id}/status`, `DELETE /contracts/{id}`
- `POST /bills/`, `GET /bills/`, `GET /bills/property/{property_id}`, `GET /bills/{id}`, `DELETE /bills/{id}`
- `POST /maintenance/`, `GET /maintenance/`, `GET /maintenance/user/{user_id}`, `GET /maintenance/{id}`, `PATCH /maintenance/{id}/status`, `DELETE /maintenance/{id}`

Full request and response schemas are available in the Swagger UI at `/docs`. See [API Error Codes](APP/Docs/ERROR_CODES.md) for documented error responses.

## Status

The core backend includes the schema, data-access layer, validation, tests, and REST endpoints for all six entities. Planned next is automatic utility bill splitting across active tenants.
