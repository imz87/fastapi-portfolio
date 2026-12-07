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

After creating `.venv` and installing the dependencies, open the repository
root in PyCharm and select the `.venv` interpreter in **Settings → Python
Interpreter**. The shared **FastAPI** run configuration uses the interpreter
assigned to the `fastapi-portfolio` PyCharm project module. Select **FastAPI**
from the run dropdown and click **Run**. No `.idea` files need to be committed.

If you clone into a differently named folder and PyCharm reports that the
project module is missing, create a local **Python** run configuration. Select
the `.venv` interpreter, set **Module name** to `uvicorn` and **Parameters** to
`main:app --reload`, and use the repository root as the working directory.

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

Create the college first with `{"name": "Engineering"}`.
Then use the college's returned ID to create a student, for example
`{"name": "Ada", "subjects": ["Math"], "college_id": 1}`.
Both create endpoints return a generated `id`. College responses include
`id` and `name`.
IDs in URLs must be positive integers. Student and college names and
individual subject entries are trimmed and cannot be blank. Student names have
a 10-character limit and must be unique across all colleges (case-sensitive).
Creating or updating a student with a name already in use returns `409`.
An empty subjects list is allowed.

Student updates use the same body as creation. To change a student's college,
submit the new `college_id`. Student responses include `college_id` as well.
College create and update requests both accept only `name`.
Deleting a college that still has students returns `409` without deleting
any records. Missing records return `404`. An unknown `college_id` on student
creation or update returns `422`.

The old `/add_new` and `/students2/{college}` routes are no longer available.
Route logs start with the operation and resource, such as `Update student`.

If an older local `bookstore.db` still has the retired college `code` column,
stop the server and run this one-time upgrade with SQLite 3.35 or later. It
keeps college IDs and student links intact. A fresh database does not need it.

```sh
sqlite3 -bail bookstore.db <<'SQL'
PRAGMA foreign_keys = ON;
BEGIN;
DROP INDEX IF EXISTS ix_college_code;
ALTER TABLE college DROP COLUMN code;
COMMIT;
SQL
```

If an older local database still contains the retired `book` table, run
`DROP TABLE IF EXISTS book;` against that SQLite file to remove the table and
its data. The app does not drop tables on startup.

For an existing `bookstore.db`, add the unique student-name index once:

```sh
sqlite3 -bail bookstore.db 'CREATE UNIQUE INDEX IF NOT EXISTS ix_student_name ON student (name);'
```

If the command fails because names are duplicated, resolve the duplicates before
retrying. Fresh databases get the index automatically.

## Student–subject graph

`GET /student-subject-graph` returns JSON with `nodes` (`id`, `name`, `kind`)
and `edges` (`source`, `target`). The edges are undirected and link students to
subjects from their existing JSON lists. Colleges are not graph nodes.

Student IDs look like `student:1` and stay the same if a student is renamed.
Subject IDs look like `subject:Math`; identical subject names share a node, and
matching is case-sensitive. Students without subjects appear as isolated nodes.

`GET /student-subject-graph/shortest-path?source=2&target=4` finds a
shortest path between two students by their positive integer IDs. Use `GET /students`
to find the IDs. Pass the raw IDs, not graph node IDs such as `student:2`.
It returns an ordered `path` of student and subject nodes and an `edge_count`.
For Grace and Ben, the sample data gives Grace → Programming → Ada → Math → Ben
(4 edges). An unknown student returns `404`. If both students exist but are
disconnected, the response is `200` with `{"path": [], "edge_count": null}`.

## API errors

Expected API errors use
[Problem Details (RFC 9457)](https://www.rfc-editor.org/rfc/rfc9457.html) with
`Content-Type: application/problem+json`. The response includes `type`, `title`,
`status`, and `detail`. For example, deleting a college with students returns
`409 Conflict` with type `/problems/foreign-key-conflict`. FastAPI's default
validation errors are unchanged.

Unexpected request failures return a generic `500` Problem Details response
with type `/problems/internal-server-error`. Exception details stay on the
server.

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
