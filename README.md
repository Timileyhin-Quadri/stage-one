# Profile Intelligence Service

A FastAPI microservice that enriches a user's profile with demographic data asynchronously. Simply send a name, and the service will predict the gender, age, and nationality by calling three external data services ([Genderize](https://genderize.io/), [Agify](https://agify.io/), and [Nationalize](https://nationalize.io/)) concurrently. It saves the results into a database using the asynchronous SQLAlchemy engine.

## Features

- **Concurrent External Requests**: Uses `httpx` and `asyncio.gather` to minimize latency when fetching demographics.
- **Robust Asynchronous Database**: Integrated with SQLite using `aiosqlite` and `SQLAlchemy 2.0` asynchronous sessions, prepared for easy drop-in replacements with PostgreSQL.
- **Custom UUIDv7 Generation**: Generates time-sortable version 7 UUIDs as primary keys for the profile entities out of the box.
- **Comprehensive Error Handling**: Consistent global error response envelopes for validations, HTTP exceptions, and runtime errors.
- **Idempotency**: Prevents duplicating requests for the same name, optimizing API usage.
- **Data Validation**: Built efficiently using **Pydantic v2**.

## Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Server**: [Uvicorn](https://www.uvicorn.org/)
- **Database ORM**: [SQLAlchemy 2.0](https://docs.sqlalchemy.org/) (Async)
- **Database Driver**: [aiosqlite](https://aiosqlite.omnilib.dev/en/stable/)
- **External Client**: [HTTPX](https://www.python-httpx.org/)

## Project Structure

```text
profile_service/
├── run.py                          # Convenience entry-point for uvicorn
├── requirements.txt                # Python dependencies
└── app/
    ├── __init__.py                 
    ├── main.py                     # App factory, CORS bindings, global error handlers
    ├── database.py                 # Async SQLAlchemy engine + session factory
    ├── models.py                   # Profile ORM definitions and constraints
    ├── schemas.py                  # Pydantic payloads/envelopes
    ├── crud.py                     # Centralized DB transaction operations
    ├── utils/
    │   ├── __init__.py
    │   └── helpers.py              # UUIDv7 logic & age-group bindings
    ├── services/
    │   ├── __init__.py
    │   └── external_apis.py        # External API interaction layer 
    └── routers/
        ├── __init__.py
        └── profiles.py             # Route handlers
```

## Setup & Installation

1. **Enter the project directory:**
   ```bash
   cd profile_service
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   
   # Activate on Windows:
   venv\Scripts\activate  
   
   # Activate on Unix/macOS:
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

To run the application locally in development mode, simply execute:

```bash
python run.py
```
*Alternatively, rely on standard uvicorn commands:*
```bash
uvicorn app.main:app --reload
```

The server will spin up on `http://127.0.0.1:8000`. 
On initial startup, it automatically provisions a local `profiles.db` SQLite database file.

### Interacting with the Documentation
FastAPI provides automatic interactive API documentation:
- **Swagger UI**: Go to [http://dict127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: Go to [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## API Endpoints Overview

All endpoints reside under `/api/profiles`.

### 1. Create a Profile
**POST** `/api/profiles`
- **Body Requirement**:
  ```json
  {
    "name": "Alex"
  }
  ```
- **Description**: Submits a name. Generates a profile, concurrently polls demographic APIs (Genderize, Agify, Nationalize), saves the result, and returns the newly enriched `ProfileFull` payload.

### 2. List Profiles
**GET** `/api/profiles`
- **Query Parameters**:
  - `gender` (optional)
  - `country_id` (optional)
  - `age_group` (optional)
- **Description**: Returns all stored profiles globally as `ProfileSummary` items. 

### 3. Retrieve a Single Profile
**GET** `/api/profiles/{id}`
- **Description**: Fetch all data traits `ProfileFull` associated with a specific UUIDv7 profile ID. Returns a `404 Not Found` if it does not exist.

### 4. Delete a Profile
**DELETE** `/api/profiles/{id}`
- **Description**: Securely erase a specified profile from the database. Returns a `204 NO CONTENT`.
