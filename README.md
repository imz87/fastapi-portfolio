# FastAPI Exercise

From this directory, create a virtual environment and install the dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the development server:

```sh
source .venv/bin/activate
python -m uvicorn main:app --reload
```

Open <http://127.0.0.1:8000/docs> for the interactive API docs.
On startup, the app creates the `student` and `college` tables in the local
`bookstore.db` file if they are missing.

When `APP_ENV` is unset, the app defaults to `development` and logs SQL
statements with bound parameter values hidden. Set `APP_ENV=production` to
disable SQL statement logging. Uvicorn access logs use the same timestamped
format as app logs.

### Run from PyCharm

Open `python/fastapi-ex1` as the PyCharm project and select the `.venv`
Python interpreter in **Settings → Python Interpreter**. Then choose the
shared **FastAPI** configuration from the run dropdown and click **Run**.
It runs the same Uvicorn command from the project directory with development
logging enabled.

## Code layout

- `main.py` wires the app and registers the routers and exception handlers.
- `routers/`, `services/`, and `schemas/` group HTTP endpoints, business logic,
  and Pydantic contracts by feature.
- `infra/` configures logging. `services/exceptions.py` defines service
  exceptions and converts exceptions into HTTP responses. The app registers
  the handlers in `main.py`.
- `db.py` owns database setup and shared persistence helpers; `models.py`
  defines the SQLAlchemy tables.

## Student and college API

| Operation | Students | Colleges |
| --- | --- | --- |
| Create (`201`) | `POST /students` | `POST /colleges` |
| List (`200`) | `GET /students` | `GET /colleges` |
| Read one (`200`) | `GET /students/{id}` | `GET /colleges/{id}` |
| Update (`200`) | `PUT /students/{id}` | `PUT /colleges/{id}` |
| Delete (`204`) | `DELETE /students/{id}` | `DELETE /colleges/{id}` |

Create the college first with `{"name": "Engineering", "code": "ENG"}`.
Then use the college's returned ID to create a student, for example
`{"name": "Ada", "subjects": ["Math"], "college_id": 1}`.
Both create endpoints return a generated `id`. College create, list, detail,
and update responses all include `id`, `name`, and `code` for each college.
College codes are unique, case-sensitive, and may contain
letters, digits, underscores, and hyphens, starting with a letter or digit.
IDs in URLs must be positive integers. Student and college names and
individual subject entries are trimmed and cannot be blank. Student names have
a 10-character limit; an empty subjects list is allowed.

Student updates still accept `{"name": "Ada", "subjects": ["Math"], "college_code": "ENG"}`.
Student responses still include `college_code`.
College updates accept `{"name": "New name"}` and leave the code unchanged.
Deleting a college that still has students returns `409` without deleting
any records. Missing records return `404`. An unknown `college_id` on student
creation or `college_code` on student update returns `422`.

The old `/add_new` and `/students2/{college}` routes are no longer available.
Route logs start with the operation and resource, such as `Update student`.

If you already have a `bookstore.db` from before college codes, stop the server
and run `python -m migrate_college_codes` once before restarting. The command
upgrades empty legacy college and student tables. If a legacy table already has
records that need codes or college assignments, the command stops without
modifying the database; those values need to be backfilled explicitly. A fresh
database does not need this step.

If an older local database still contains the retired `book` table, run
`DROP TABLE IF EXISTS book;` against that SQLite file to remove the table and
its data. The app does not drop tables on startup.

## API errors

Duplicate inserts return `409 Conflict` as
[Problem Details (RFC 9457)](https://www.rfc-editor.org/rfc/rfc9457.html) with
`Content-Type: application/problem+json`. The response includes `type`, `title`,
`status`, and `detail`. Clients can identify duplicate inserts by the type
`/problems/duplicate-record` rather than parsing the detail message. FastAPI's
default validation errors are unchanged.

## Run the tests

From this directory, with the virtual environment active:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

- `tests/api/`: Use FastAPI's `TestClient` and mock the service layer. Keep one
  test per HTTP method and path; assert the response and the service call.
- `tests/schemas/`: Exercise request validation directly, including invalid
  fields and normalization.
- `tests/services/`: Call services directly with isolated SQLite databases.
  Cover successful operations, missing records, and database conflicts.
- `tests/persistence/`: Test low-level database helpers such as error translation
  and transaction rollback.

No running server or database setup is needed.
