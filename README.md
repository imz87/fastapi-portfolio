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

Open <http://127.0.0.1:8000/> for the API response or
<http://127.0.0.1:8000/docs> for the interactive API docs.
On startup, the app creates the `book` table in the local `bookstore.db` file
if the table is missing.

### Run from PyCharm

Open `python/fastapi-ex1` as the PyCharm project and select the `.venv`
Python interpreter in **Settings → Python Interpreter**. Then choose the
shared **FastAPI** configuration from the run dropdown and click **Run**.
It runs the same Uvicorn command as above from the project directory.

## Run the tests

From this directory, with the virtual environment active:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

The tests use FastAPI's `TestClient` and temporary SQLite files; no running
server or database setup is needed.
