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

Open <http://127.0.0.1:8000/docs> for the interactive API docs.
On startup, the app creates the `student` and `college` tables in the local
`bookstore.db` file if they are missing.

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
| `POST /colleges/add_new` | `{"name": "Engineering", "code": "ENG"}` |
| `POST /students/add_new` | `{"name": "Ada", "subjects": ["Math"], "college_code": "ENG"}` |

Create the college first. `GET /colleges` lists names and codes for a picker.
College codes are unique and case-sensitive. Both inserts return a generated
`id`, and student inserts keep the college ID as an internal foreign key.
An unknown college code returns `422` Problem Details. `POST /students/` and
`POST /students2/{college}` keep their existing behavior and do not write to
the database.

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

The tests use FastAPI's `TestClient` and temporary SQLite files; no running
server or database setup is needed.
