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
APP_ENV=development python -m uvicorn main:app --reload
```

Open <http://127.0.0.1:8000/> for the API response or
<http://127.0.0.1:8000/docs> for the interactive API docs.
On startup, the app creates the `book`, `student`, and `college` tables in
the local `bookstore.db` file if they are missing.

`APP_ENV=development` enables SQL statement logging. Bound parameter values
are hidden. Uvicorn access logs use the same timestamped format as app logs.

### Run from PyCharm

Open `python/fastapi-ex1` as the PyCharm project and select the `.venv`
Python interpreter in **Settings → Python Interpreter**. Then choose the
shared **FastAPI** configuration from the run dropdown and click **Run**.
It runs the same Uvicorn command from the project directory with development
logging enabled.

## Student and college inserts

| Endpoint | Example request body |
| --- | --- |
| `POST /students/add_new` | `{"id": 1, "name": "Ada", "subjects": ["Math"]}` |
| `POST /colleges/add_new` | `{"id": 1, "name": "Engineering"}` |

Both endpoints return the saved record. `POST /students/` and
`POST /students2/{college}` keep their existing behavior and do not write to
the database.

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

The tests use FastAPI's `TestClient` and temporary SQLite files; no running
server or database setup is needed.
